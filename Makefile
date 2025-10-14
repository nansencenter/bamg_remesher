# Main Remesher Project Makefile
# Builds the bamg library and links the main executable

# Compiler settings
CXX = g++
CXXFLAGS = -std=c++14 -O3 -fPIC

# Detect OS for library handling
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Linux)
    BAMG_LIB = bamg/lib/libbamg.so.1
    RPATH_FLAG = -Wl,-rpath,$(shell pwd)/bamg/lib
endif
ifeq ($(UNAME_S),Darwin)
    BAMG_LIB = bamg/lib/libbamg.1.dylib
    RPATH_FLAG = -Wl,-rpath,$(shell pwd)/bamg/lib
endif

# Include and library paths
INCLUDES = -Ibamg/include
LIBDIRS = -Lbamg/lib
LIBS = -lbamg

# Source files
SOURCES = main.cpp
OBJECTS = $(SOURCES:.cpp=.o)
TARGET = remesher

# Default target
.PHONY: all clean clean-bamg clean-all rebuild rebuild-all debug help

all: $(TARGET)

# Build the main executable
$(TARGET): $(OBJECTS) $(BAMG_LIB)
	@echo "Linking executable: $@"
	$(CXX) $(OBJECTS) $(LIBDIRS) $(LIBS) $(RPATH_FLAG) $(LDFLAGS) -o $@

# Compile source files
%.o: %.cpp
	@echo "Compiling: $<"
	$(CXX) $(CXXFLAGS) $(INCLUDES) -c $< -o $@

# Build bamg library
$(BAMG_LIB):
	@echo "Building bamg library..."
	$(MAKE) -C bamg shared

# Clean main project only
clean:
	@echo "Cleaning main project..."
	rm -f $(OBJECTS) $(TARGET)

# Clean bamg library only  
clean-bamg:
	@echo "Cleaning bamg library..."
	$(MAKE) -C bamg clean

# Clean everything
clean-all: clean clean-bamg
	@echo "All build artifacts cleaned."

# Rebuild main project only
rebuild: clean all

# Rebuild everything
rebuild-all: clean-all all

# Debug configuration
debug:
	@echo "=== Main Project Build Configuration ==="
	@echo "CXX: $(CXX)"
	@echo "CXXFLAGS: $(CXXFLAGS)"
	@echo "LDFLAGS: $(LDFLAGS)"
	@echo "OpenMP available: $(OPENMP_TEST)"
	@echo "OS: $(UNAME_S)"
	@echo "INCLUDES: $(INCLUDES)"
	@echo "LIBDIRS: $(LIBDIRS)"
	@echo "LIBS: $(LIBS)"
	@echo "RPATH: $(RPATH_FLAG)"
	@echo "Bamg library: $(BAMG_LIB)"
	@echo "Sources: $(SOURCES)"
	@echo "Objects: $(OBJECTS)"
	@echo "Target: $(TARGET)"
	@echo ""
	@echo "=== Bamg Library Configuration ==="
	@$(MAKE) -C bamg debug

# Help
help:
	@echo "Remesher Project Makefile"
	@echo "========================="
	@echo "Targets:"
	@echo "  all         - Build bamg library and main executable (default)"
	@echo "  clean       - Clean main project only"
	@echo "  clean-bamg  - Clean bamg library only"
	@echo "  clean-all   - Clean everything"
	@echo "  rebuild     - Rebuild main project only"
	@echo "  rebuild-all - Rebuild everything from scratch"
	@echo "  debug       - Show build configuration"
	@echo "  help        - Show this help message"
	@echo ""
	@echo "The bamg library will be built automatically when needed."