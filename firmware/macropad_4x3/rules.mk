SRC += matrix.c
SRC += led_power.c
LDFLAGS += -Wl,--wrap=ws2812_flush

ANALOG_DRIVER_REQUIRED = yes
