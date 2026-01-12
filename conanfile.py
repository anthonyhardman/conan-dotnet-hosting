import os
from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.files import get, copy


class DotnetHostingConan(ConanFile):
    name = "dotnet-hosting"
    version = "8.0"
    license = "MIT"
    description = "Conan package for .NET hosting (nethost)"
    url = "https://github.com/anthonyhardman/conan-dotnet-hosting"

    settings = "os", "arch"

    def validate(self):
        if str(self.settings.os) != "Linux":
            raise ConanInvalidConfiguration("This package only supports Linux")
        if str(self.settings.arch) != "x86_64":
            raise ConanInvalidConfiguration("This package only supports x86_64")

    def source(self):
        rid = self._get_rid()
        sdk_version = self._get_dotnet_sdk_version()
        sdk_download_url = f"https://builds.dotnet.microsoft.com/dotnet/Sdk/{sdk_version}/dotnet-sdk-{sdk_version}-{rid}.tar.gz"
        sdk_sha256 = "5a306ca2f114da1641f5c70596de6ba64a771237f4e7dd1957c99b7b476c1e85"
        get(
            self,
            url=sdk_download_url,
            sha256=sdk_sha256,
            destination=os.path.join(str(self.source_folder), "dotnet"),
            strip_root=True,
        )

    def package(self):
        src = os.path.join(str(self.source_folder), "dotnet")
        dst = os.path.join(str(self.package_folder), "dotnet")
        copy(self, "*", src=src, dst=dst)

    def package_info(self):
        dotnet_root = os.path.join(str(self.package_folder), "dotnet")
        self.runenv_info.define("DOTNET_ROOT", dotnet_root)
        self.runenv_info.prepend_path("PATH", dotnet_root)
        self.cpp_info.set_property("dotnet_root", dotnet_root)

        rid = self._get_rid()
        dotnet_version = self._detect_host_pack_version(dotnet_root, rid)
        nethost_path = os.path.join(
            "dotnet",
            "packs",
            f"Microsoft.NETCore.App.Host.{rid}",
            dotnet_version,
            "runtimes",
            rid,
            "native",
        )

        self.cpp_info.includedirs = [nethost_path]
        self.cpp_info.libdirs = [nethost_path]
        self.cpp_info.libs = ["nethost"]

    def _get_rid(self):
        return "linux-x64"

    def _get_dotnet_sdk_version(self):
        return "8.0.416"

    def _detect_host_pack_version(self, dotnet_root, rid):
        host_pack_root = os.path.join(
            dotnet_root, "packs", f"Microsoft.NETCore.App.Host.{rid}"
        )

        if not os.path.isdir(host_pack_root):
            raise ConanInvalidConfiguration(f"Host pack not found at {host_pack_root}")

        versions = sorted([
            d
            for d in os.listdir(host_pack_root)
            if os.path.isdir(os.path.join(host_pack_root, d))
        ])

        if not versions:
            raise ConanInvalidConfiguration(
                f"No host pack versions found in {host_pack_root}"
            )

        return versions[-1]
