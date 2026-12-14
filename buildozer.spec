[app]
title = 单位换算
package.name = unitconvert
package.domain = org.unitconvertlocal
source.dir = .
source.include_exts = py,png,ttf,wav,txt
source.exclude_dirs = tests,build,dist,termux,.git,.buildozer
version = 1.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
icon.filename = android_icon.png
android.archs = arm64-v8a
android.api = 36
android.ndk = 29
android.minapi = 24
android.accept_sdk_license = True
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
