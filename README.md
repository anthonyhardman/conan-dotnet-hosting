# conan-dotnet-hosting

Conan package for .NET hosting (nethost) - enables embedding the .NET runtime in native applications.

## Usage

```bash
conan create .
```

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
find_package(dotnet-hosting REQUIRED)
target_link_libraries(myapp dotnet-hosting::dotnet-hosting)
```

## Limitations

- Linux x86_64 only (currently)
