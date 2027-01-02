# Firmware cua cuon: ESP32-WROOM-32 + ESP RainMaker (ESP-IDF 5.5)
cmake_minimum_required(VERSION 3.16)
# Phien ban firmware: release.ps1 tu tang, khong sua tay
set(PROJECT_VER "0.9.0")
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(roller_door)
