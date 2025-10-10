# Makefile for remesher project

# Compiler and flags
CXX = mpicxx
CXXFLAGS = -O3 -pthread -fPIC -fopenmp -std=c++14 -ftemplate-depth-256 -Wno-inline -DHAVE_CONFIG_H -D_MULTITHREADING_
INCLUDES = -Ibamg/include
LDFLAGS = -Lbamg/lib -lbamg -Wl,-rpath,$(shell pwd)/bamg/lib

# Source and object files
SOURCES = main.cpp
OBJECTS = main.o
TARGET = remesher

# Bamg library paths
BAMG_SRC_DIR = bamg/src
BAMG_LIB_DIR = bamg/lib
KERNEL := $(shell uname -s)

ifeq ($(KERNEL),Linux)
	BAMG_LIB = $(BAMG_LIB_DIR)/libbamg.so.1.0
else
	BAMG_LIB = $(BAMG_LIB_DIR)/libbamg.dylib
endif

# Default target
all: $(TARGET)

# Rule to build the bamg library
$(BAMG_LIB):
	@echo "Building bamg library..."
	$(MAKE) -C $(BAMG_SRC_DIR)

# Rule to build the executable (depends on bamg library)
$(TARGET): $(OBJECTS) $(BAMG_LIB)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJECTS) $(LDFLAGS)
	chmod u+x $@

# Rule to build object files
%.o: %.cpp
	$(CXX) $(CXXFLAGS) $(INCLUDES) -c $< -o $@

# Clean target
clean:
	rm -f $(OBJECTS) $(TARGET)

# Clean bamg library
clean-bamg:
	$(MAKE) -C $(BAMG_SRC_DIR) clean

# Clean everything (including bamg)
clean-all: clean clean-bamg

# Rebuild target
rebuild: clean all

# Rebuild everything (including bamg)
rebuild-all: clean-all all

# Phony targets
.PHONY: all clean clean-bamg clean-all rebuild rebuild-all

# Print variables for debugging
debug:
	@echo "CXX: $(CXX)"
	@echo "CXXFLAGS: $(CXXFLAGS)"
	@echo "INCLUDES: $(INCLUDES)"
	@echo "LDFLAGS: $(LDFLAGS)"
	@echo "SOURCES: $(SOURCES)"
	@echo "OBJECTS: $(OBJECTS)"
	@echo "TARGET: $(TARGET)"