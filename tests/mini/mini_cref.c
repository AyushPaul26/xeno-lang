#include <stdint.h>

void cref_relu(float *out, float *x) {
    for (int i = 0; i < 16; ++i) out[i] = x[i] > 0.0f ? x[i] : 0.0f;
}

float cref_dot(float *a, float *b) {
    float s = 0.0f;
    for (int i = 0; i < 16; ++i) s += a[i] * b[i];
    return s;
}
