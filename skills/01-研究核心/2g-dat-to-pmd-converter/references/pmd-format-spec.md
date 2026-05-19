# PMD 格式规范（PmagPy 可读）

## 文件结构

```
[空行]
[样品头]  样品名   a=X.X   b=X.X   s=X.X   d=X.X   v=X.XE-6m3
[列头]    PAL  Xc (Am2)  Yc (Am2)  Zc (Am2)  MAG(A/m)   Dg    Ig    Ds    Is   a95
[数据行]  NRM  X.XE-XX  X.XE-XX  X.XE-XX  X.XE-XX  XXX.X  XX.X  XXX.X  XX.X  0.0
...
[Ctrl+Z]  \x1a
```

## 列格式

- Xc/Yc/Zc: `.2E` 格式（2位有效数字科学计数法）
- MAG: `.2E` 格式
- Dg/Ig/Ds/Is: `.1f` 格式（1位小数）
- a95: 固定 `0.0`

## 行终止

使用 `\r\n`（Windows 换行），末尾 `\x1a`（Ctrl+Z）

## Dg/Ig vs Ds/Is

- **Dg, Ig** = Geographic coordinates（地理坐标系）
- **Ds, Is** = Tilt-corrected coordinates（层面校正后坐标系）
- Ds/Is 必须通过 tilt correction 从 Dg/Ig 计算，不能直接从仪器读取

## 验证样本

25FY01A NRM:
- Xc=-2.93E-06, Yc=4.02E-06, Zc=6.99E-06, MAG=8.58E-01
- Dg=79.2, Ig=44.7, Ds=30.0, Is=48.6

25FY01B NRM:
- Xc=-2.37E-06, Yc=-6.36E-07, Zc=2.15E-06, MAG=3.27E-01
- Dg=27.6, Ig=56.0, Ds=355.6, Is=27.5
