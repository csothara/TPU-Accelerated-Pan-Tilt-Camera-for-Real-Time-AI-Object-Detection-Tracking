--- PCI ---
00:00.0 PCI bridge: Rockchip Electronics Co., Ltd RK3399 PCI Express Root Port
01:00.0 System peripheral: Global Unichip Corp. Coral Edge TPU
--- USB ---
Bus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 006 Device 001: ID 1d6b:0001 Linux Foundation 1.1 root hub
Bus 005 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 003 Device 001: ID 1d6b:0001 Linux Foundation 1.1 root hub
Bus 004 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
--- Coral / cameras / I2C ---
crw-rw---- 1 root apex  120, 0 Dec 18 14:41 /dev/apex_0
crw-rw---- 1 root i2c    89, 0 Dec 18 14:41 /dev/i2c-0
crw-rw---- 1 root i2c    89, 1 Dec 18 14:41 /dev/i2c-1
crw-rw---- 1 root i2c    89, 4 Dec 18 14:41 /dev/i2c-4
crw-rw---- 1 root i2c    89, 7 Dec 18 14:41 /dev/i2c-7
crw-rw---- 1 root i2c    89, 9 Dec 18 14:41 /dev/i2c-9
crw-rw---- 1 root video  81, 0 Dec 18 14:41 /dev/video0
crw-rw---- 1 root video  81, 1 Dec 18 14:41 /dev/video1
crw-rw---- 1 root video  81, 2 Dec 18 14:41 /dev/video2
crw-rw---- 1 root video  81, 3 Dec 18 14:41 /dev/video3
crw-rw---- 1 root video  81, 4 Dec 18 14:41 /dev/video4
lrwxrwxrwx 1 root root       6 Dec 18 14:41 /dev/video-camera0 -> video0
--- i2cdetect bus 7 ---
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:                         -- -- -- -- -- -- -- -- 
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
20: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
40: 40 -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
60: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
70: 70 -- -- -- -- -- -- --                         
