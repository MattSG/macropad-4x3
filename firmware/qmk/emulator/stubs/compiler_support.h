#pragma once
#define STATIC_ASSERT _Static_assert
#ifndef ARRAY_SIZE
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#endif
