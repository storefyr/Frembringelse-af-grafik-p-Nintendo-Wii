.SUFFIXES:

ifeq ($(strip $(DEVKITPPC)),)
$(error DEVKITPPC skal pege på devkitPPC)
endif

include $(DEVKITPPC)/wii_rules

TARGET := reaktorvagt
BUILD := build
INCLUDES := ../motor ../program/source

CFLAGS = -g -O2 -Wall -Wextra -Werror $(MACHDEP) $(INCLUDE) $(EXTRA_CFLAGS)
CXXFLAGS = $(CFLAGS)
LDFLAGS = -g $(MACHDEP) -Wl,-Map,$(notdir $@).map
LIBS := -lwiiuse -lbte -lasnd $(EXTRA_LIBS) -logc -lm
LIBDIRS :=

ifneq ($(BUILD),$(notdir $(CURDIR)))

export OUTPUT := $(CURDIR)/$(TARGET)
export VPATH := $(CURDIR)/source $(CURDIR)/../motor $(CURDIR)/../program/source
export DEPSDIR := $(CURDIR)/$(BUILD)

CFILES := main.c game.c content.c motor.c navigation.c controller_selection.c measurement.c camera.c data.c fst.c $(EXTRA_CFILES)
CPPFILES :=
sFILES :=
SFILES :=
export LD := $(CC)
export OFILES := $(CFILES:.c=.o)
export INCLUDE := $(foreach dir,$(INCLUDES),-iquote $(CURDIR)/$(dir)) \
	-I$(CURDIR)/$(BUILD) -I$(LIBOGC_INC)
export LIBPATHS := -L$(LIBOGC_LIB) $(foreach dir,$(LIBDIRS),-L$(dir)/lib)

.PHONY: all clean

all: $(BUILD)

$(BUILD):
	@mkdir -p $@
	@$(MAKE) --no-print-directory -C $@ -f $(CURDIR)/Makefile

clean:
	@rm -rf $(BUILD) $(OUTPUT).elf $(OUTPUT).dol

else

DEPENDS := $(OFILES:.o=.d)

$(OUTPUT).dol: $(OUTPUT).elf
$(OUTPUT).elf: $(OFILES)

-include $(DEPENDS)

endif
