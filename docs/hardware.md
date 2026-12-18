# Hardware and system configuration

## Bill of materials
| Component | Details |
|---|---|
| Board | Radxa ROCK 4SE (RK3399) |
| AI accelerator | Google Coral M.2 Accelerator, B+M key (model NA1), single Edge TPU, on the PCIe M.2 slot |
| Camera | Raspberry Pi Camera v2 (IMX219) on the CSI connector |
| Servo driver | PCA9685 (I2C address `0x40`, bus I2C7) |
| Servos | 2x DM996 (pan and tilt), driven by the PCA9685, with a separate power supply |

## Operating system
- Debian 12
- Kernel 6.1.115-8-rk2501
- Overlays enabled: I2C7 and the Raspberry Pi camera v2 overlay (`rock-4-rpi-camera-v2`)

## Detected devices

### PCI
```
00:00.0 PCI bridge: Rockchip Electronics Co., Ltd RK3399 PCI Express Root Port
01:00.0 System peripheral: Global Unichip Corp. Coral Edge TPU
```

### Device nodes
```
/dev/apex_0     Coral Edge TPU
/dev/i2c-7      I2C bus used for the PCA9685
/dev/video0     Camera (symlink: /dev/video-camera0)
```

### I2C scan (bus 7)
```
$ sudo i2cdetect -y 7
40: 40
70: 70
```

- `0x40`: PCA9685 servo driver
