[app]
title = 单位换算
package.name = unitconvert
package.domain = org.unitconvertlocal
source.dir = .
source.include_exts = py,png
source.exclude_dirs = tests,build,dist,termux,.git,.buildozer
version = 1.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
icon.filename = android_icon.png
android.archs = arm64-v8a
android.minapi = 24

[buildozer]
log_level = 2
warn_on_root = 1

