#!/usr/bin/env python3
"""Compiler and runtime tests for XL v0.1. Run: python xeno-lang/tests/test_xlc.py"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import xlc  # noqa: E402


def compile_src(src):
    return xlc.compile_source(src)


class TestXL(unittest.TestCase):
    def test_dot(self):
        code, manifest = compile_src("""
const N: usize = 8
@export
fn dot(a: f32[N], b: f32[N]) -> f32 {
  let acc: f32 = 0.0
  for i in 0..N { acc += a[i] * b[i] }
  return acc
}
""")
        self.assertIn("float xl_dot(float *restrict a, float *restrict b)", code)
        self.assertEqual(manifest[0]["name"], "dot")
        self.assertEqual(manifest[0]["args"][0]["len"], 8)

    def test_bitwise_and_hex(self):
        code, _ = compile_src("""
@export
fn mix(x: u32, y: u32) -> u32 {
  let z: u32 = x ^ (y << 3)
  z = z & 0xFFFF
  z |= (x >> 2)
  return ~z
}
""")
        self.assertIn("0xFFFF", code)
        self.assertIn("^", code)

    def test_2d_index(self):
        code, _ = compile_src("""
const M: usize = 4
const N: usize = 8
@export
fn first(m: f32[M][N], out: f32[M]) -> void {
  for i in 0..M { out[i] = m[i, 0] }
}
""")
        self.assertIn("(m)[(i)*8 + 0]", code)

    def test_local_array_and_ternary(self):
        code, _ = compile_src("""
const N: usize = 4
@export
fn f(x: f32[N]) -> f32 {
  let t: f32[N]
  for i in 0..N { t[i] = x[i] > 0.0 ? x[i] : 0.0 }
  return t[0]
}
""")
        self.assertIn("float t[4] = {0};", code)

    def test_array_copy(self):
        code, _ = compile_src("""
const N: usize = 4
fn g(x: f32[N]) -> f32 {
  let t: f32[N] = x
  return t[0]
}
""")
        self.assertIn("memcpy(t, x, sizeof(t));", code)

    def test_shape_error(self):
        with self.assertRaises(xlc.XLError):
            compile_src("""
const N: usize = 4
fn f(a: f32[N]) -> f32 { return a[0] }
fn g(a: f32[8]) -> f32 { return f(a) }
""")

    def build_and_run_c(self, *sources, output):
        build = subprocess.run(
            ["gcc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
             "-I", os.path.join(ROOT, "runtime"), *sources, "-o", output, "-lm"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(build.returncode, 0, build.stderr)
        run = subprocess.run([output], capture_output=True, text=True, timeout=10)
        self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout

    def test_end_to_end_gcc(self):
        src = """
const N: usize = 32
@export
fn dot(a: f32[N], b: f32[N]) -> f32 {
  let acc: f32 = 0.0
  for i in 0..N { acc += a[i] * b[i] }
  return acc
}
"""
        driver = r"""
#include <stdio.h>

float xl_dot(float *restrict a, float *restrict b);

int main(void) {
    float a[32], b[32];
    for (int i = 0; i < 32; ++i) {
        a[i] = i - 8;
        b[i] = i % 5 - 2;
    }
    printf("%.9g\n", xl_dot(a, b));
    return 0;
}
"""
        code, _ = compile_src(src)
        with tempfile.TemporaryDirectory() as d:
            kernel = os.path.join(d, "kernel.c")
            main = os.path.join(d, "driver.c")
            with open(kernel, "w") as f:
                f.write(code)
            with open(main, "w") as f:
                f.write(driver)
            result = self.build_and_run_c(kernel, main, output=os.path.join(d, "dot.exe"))
        expected = sum((i - 8) * (i % 5 - 2) for i in range(32))
        self.assertEqual(float(result), expected)

    def test_native_runtime(self):
        with tempfile.TemporaryDirectory() as d:
            result = self.build_and_run_c(os.path.join(HERE, "test_runtime.c"),
                                          output=os.path.join(d, "runtime.exe"))
        self.assertEqual(result.strip(), "runtime OK")


if __name__ == "__main__":
    unittest.main()
