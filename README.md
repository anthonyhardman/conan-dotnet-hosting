# conan-dotnet-hosting

Conan package for .NET hosting - provides hostfxr headers and runtime paths for embedding the .NET runtime in native applications.

## Features

- Headers-only target (no link-time dependencies)
- Exports CMake variables for runtime paths
- Supports dynamic loading of hostfxr via `dlopen`/`LoadLibrary`

## Supported Platforms

- Linux x86_64
- Windows x86_64

## Installation

```bash
conan create . --build=missing
```

## Usage

In your project's `conanfile.txt`:
```ini
[requires]
dotnet-hosting/8.0

[generators]
CMakeDeps
CMakeToolchain
```

In `CMakeLists.txt`:
```cmake
find_package(dotnet-hosting CONFIG REQUIRED)

add_executable(myapp main.cpp)
target_link_libraries(myapp PRIVATE dotnet-hosting::headers)

# Copy .NET runtime into your bundle
set(_bundle_dir "$<TARGET_FILE_DIR:myapp>")
add_custom_command(TARGET myapp POST_BUILD
  COMMAND ${CMAKE_COMMAND} -E make_directory "${_bundle_dir}/dotnet"
  COMMAND ${CMAKE_COMMAND} -E copy_directory "${DOTNET_ROOT}/host"   "${_bundle_dir}/dotnet/host"
  COMMAND ${CMAKE_COMMAND} -E copy_directory "${DOTNET_ROOT}/shared" "${_bundle_dir}/dotnet/shared"
)
```

## Exported CMake Variables

After `find_package(dotnet-hosting)`, these variables are available:

| Variable | Description |
|----------|-------------|
| `DOTNET_ROOT` | Path to the .NET SDK root in the Conan package |
| `DOTNET_HOST_PACK_NATIVE_DIR` | Path to native headers (hostfxr.h, coreclr_delegates.h) |
| `DOTNET_HOSTFXR_PATH` | Full path to the hostfxr library |

## Runtime Loading

At runtime, load hostfxr relative to your executable (not from the Conan cache):

```cpp
#include <hostfxr.h>

// Load from your bundled dotnet directory
// e.g., exe_dir/dotnet/host/fxr/<version>/libhostfxr.so
```