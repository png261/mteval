#pragma once
#include <cstdint>
#include <algorithm>
#include <cmath>

struct SancovTelemetry {
    uint64_t total_cmps = 0;
    uint64_t total_geps = 0;
    uint64_t total_divs = 0;
    uint64_t min_div_val = UINT64_MAX;
    double min_cmp_dist = 1e18;
    bool active = false;

    void reset() {
        total_cmps = 0;
        total_geps = 0;
        total_divs = 0;
        min_div_val = UINT64_MAX;
        min_cmp_dist = 1e18;
        active = true;
    }
    void stop() { active = false; }
};

static thread_local SancovTelemetry g_sancov;
static thread_local bool g_in_hook = false;

extern "C" {
void __sanitizer_cov_trace_pc_guard_init(uint32_t *start, uint32_t *stop) {}
void __sanitizer_cov_trace_pc_guard(uint32_t *guard) {}

static inline void record_cmp(uint64_t a, uint64_t b) {
    if (!g_sancov.active || g_in_hook) return;
    g_in_hook = true;
    g_sancov.total_cmps++;
    double diff = std::fabs(static_cast<double>(a) - static_cast<double>(b));
    if (diff < g_sancov.min_cmp_dist) g_sancov.min_cmp_dist = diff;
    g_in_hook = false;
}

#define DEF_CMP_HOOK(N, T) \
void __sanitizer_cov_trace_cmp##N(T a, T b) { record_cmp(a, b); } \
void __sanitizer_cov_trace_const_cmp##N(T a, T b) { record_cmp(a, b); }

DEF_CMP_HOOK(1, uint8_t)
DEF_CMP_HOOK(2, uint16_t)
DEF_CMP_HOOK(4, uint32_t)
DEF_CMP_HOOK(8, uint64_t)

void __sanitizer_cov_trace_gep(uintptr_t idx) {
    if (!g_sancov.active || g_in_hook) return;
    g_in_hook = true;
    g_sancov.total_geps++;
    g_in_hook = false;
}

void __sanitizer_cov_trace_div8(uint64_t val) {
    if (!g_sancov.active || g_in_hook) return;
    g_in_hook = true;
    g_sancov.total_divs++;
    if (val < g_sancov.min_div_val) g_sancov.min_div_val = val;
    g_in_hook = false;
}
void __sanitizer_cov_trace_div4(uint32_t val) {
    __sanitizer_cov_trace_div8(val);
}
}
