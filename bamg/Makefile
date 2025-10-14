# Bamg Library Makefile
# Compiles all C++ files in src/ and creates shared/static libraries

# Compiler and flags
CXX = g++
CXXFLAGS = -std=c++14 -fPIC -O3
LDFLAGS = -shared


# Detect OS for library extension
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Linux)
    LIB_EXT = so
    LIB_VERSION = so.1
endif
ifeq ($(UNAME_S),Darwin)
    LIB_EXT = dylib
    LIB_VERSION = 1.dylib
    LDFLAGS = -dynamiclib -install_name @rpath/libbamg.$(LIB_VERSION)
endif

# Directories
SRC_DIR = src
INCLUDE_DIR = include
LIB_DIR = lib
OBJ_DIR = obj

# Create directories if they don't exist
$(shell mkdir -p $(LIB_DIR) $(OBJ_DIR))

# Include paths
INCLUDES = -I$(INCLUDE_DIR)

# Find all C++ source files in src directory
SOURCES = $(wildcard $(SRC_DIR)/*.cpp)
OBJECTS = $(SOURCES:$(SRC_DIR)/%.cpp=$(OBJ_DIR)/%.o)

# Library names
SHARED_LIB = $(LIB_DIR)/libbamg.$(LIB_EXT)
SHARED_LIB_VERSION = $(LIB_DIR)/libbamg.$(LIB_VERSION)
STATIC_LIB = $(LIB_DIR)/libbamg.a

# Default target
.PHONY: all shared static clean install debug help

all: shared static

# Shared library target
shared: $(SHARED_LIB_VERSION)
	@echo "Creating symlink..."
	@cd $(LIB_DIR) && ln -sf libbamg.$(LIB_VERSION) libbamg.$(LIB_EXT)

$(SHARED_LIB_VERSION): $(OBJECTS)
	@echo "Creating shared library: $@"
	$(CXX) $(LDFLAGS) -o $@ $^

# Static library target  
static: $(STATIC_LIB)

$(STATIC_LIB): $(OBJECTS)
	@echo "Creating static library: $@"
	ar rcs $@ $^

# Compile object files
$(OBJ_DIR)/%.o: $(SRC_DIR)/%.cpp
	@echo "Compiling: $<"
	$(CXX) $(CXXFLAGS) $(INCLUDES) -c $< -o $@

# Auto-generate dependencies
$(OBJ_DIR)/%.d: $(SRC_DIR)/%.cpp
	@echo "Generating dependencies for: $<"
	@$(CXX) $(CXXFLAGS) $(INCLUDES) -MM -MT $(OBJ_DIR)/$*.o $< > $@

# Include dependency files if they exist
-include $(OBJECTS:.o=.d)

# Clean build artifacts
clean:
	@echo "Cleaning bamg library build artifacts..."
	rm -rf $(OBJ_DIR)
	rm -f $(LIB_DIR)/libbamg.*

# Install libraries (optional)
install: all
	@echo "Installing bamg library..."
	@if [ -d "/usr/local/lib" ]; then \
		cp $(SHARED_LIB_VERSION) /usr/local/lib/; \
		cp $(STATIC_LIB) /usr/local/lib/; \
		cd /usr/local/lib && ln -sf libbamg.$(LIB_VERSION) libbamg.$(LIB_EXT); \
		echo "Libraries installed to /usr/local/lib"; \
	else \
		echo "Cannot install: /usr/local/lib does not exist"; \
	fi
	@if [ -d "/usr/local/include" ]; then \
		cp -r $(INCLUDE_DIR)/* /usr/local/include/; \
		echo "Headers installed to /usr/local/include"; \
	else \
		echo "Cannot install headers: /usr/local/include does not exist"; \
	fi

# Debug: Print all variables
debug:
	@echo "=== Bamg Library Build Configuration ==="
	@echo "CXX: $(CXX)"
	@echo "CXXFLAGS: $(CXXFLAGS)"
	@echo "LDFLAGS: $(LDFLAGS)"
	@echo "INCLUDES: $(INCLUDES)"
	@echo "OpenMP available: $(OPENMP_TEST)"
	@echo "OS: $(UNAME_S)"
	@echo "Library extension: $(LIB_EXT)"
	@echo "Versioned library: $(LIB_VERSION)"
	@echo "Sources found: $(words $(SOURCES)) files"
	@echo "Sources: $(notdir $(SOURCES))"
	@echo "Objects: $(notdir $(OBJECTS))"
	@echo "Shared library: $(SHARED_LIB_VERSION)"
	@echo "Static library: $(STATIC_LIB)"

# Help target
help:
	@echo "Bamg Library Makefile"
	@echo "====================="
	@echo "Targets:"
	@echo "  all     - Build both shared and static libraries (default)"
	@echo "  shared  - Build shared library only"
	@echo "  static  - Build static library only"
	@echo "  clean   - Remove all build artifacts"
	@echo "  install - Install libraries and headers to system"
	@echo "  debug   - Show build configuration"
	@echo "  help    - Show this help message"
	@echo ""
	@echo "The library will be created as:"
	@echo "  $(SHARED_LIB_VERSION) (shared)"
	@echo "  $(STATIC_LIB) (static)"