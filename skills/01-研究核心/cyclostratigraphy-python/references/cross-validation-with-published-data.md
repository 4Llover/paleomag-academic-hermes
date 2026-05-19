# Cross-Validation with Published Data

## When to Use
Before reporting cyclostratigraphic results, always cross-check against published data from the same or adjacent sections. A >50% deviation in sedimentation rate or period identification signals an error.

## Workflow

### 1. Locate Reference Data
- ScienceDirect supplementary materials: `1-s2.0-S{article_id}-mmc{n}.xlsx`
- PANGAEA datasets
- MagIC database (earthref.org/MagIC)
- Published appendices

### 2. Extract Sedimentation Rate from Age-Depth Model
```python
import pandas as pd

# Read published age data (e.g., astronomical calibration ages)
df = pd.read_excel('mmc1.xlsx', sheet_name='Carbon isotope')
ages = pd.to_numeric(df['Astronomical calibrated age (Ma)'], errors='coerce').dropna()
depths = pd.to_numeric(df['Integrated depth (m)'], errors='coerce').dropna()

# Calculate average sedimentation rate
age_range = ages.max() - ages.min()  # Myr
depth_range = depths.max() - depths.min()  # m
sed_rate = depth_range / age_range  # m/Myr = mm/kyr = 0.1 cm/kyr
sed_rate_cm_kyr = sed_rate * 10  # convert to cm/kyr
```

### 3. Compare with Your Results
```python
# Your analysis
your_sed_rate = 4.5  # cm/kyr
# Published reference
ref_sed_rate = 45.9  # cm/kyr

deviation = abs(your_sed_rate - ref_sed_rate) / ref_sed_rate * 100
if deviation > 50:
    print(f"⚠️ WARNING: Sedimentation rate deviation {deviation:.1f}% exceeds 50%")
    print("Possible causes:")
    print("  1. Data range too short for reliable estimation")
    print("  2. Wrong proxy or detrending method")
    print("  3. Need to use Acycle/COCO for proper analysis")
```

### 4. Verify Period Identification
```python
# Check if observed periods match expected Milankovitch cycles
for name, period_kyr in {'E': 405, 'e': 100, 'O': 40, 'P': 20}.items():
    expected_cm = period_kyr * ref_sed_rate
    # Find closest observed peak
    closest_idx = np.argmin(np.abs(observed_periods - expected_cm))
    deviation = abs(observed_periods[closest_idx] - expected_cm) / expected_cm * 100
    print(f"{name}: expected {expected_cm:.0f} cm, observed {observed_periods[closest_idx]:.0f} cm, dev {deviation:.1f}%")
```

## Real-World Example: Pangling Section

### Published (Li Haiyan et al., 2022, GPC 209, 103749)
- Zhengjiatang section: 931 samples, 0.02-48.45 m
- Wuhe section: 2807 samples, 61.44-112.03 m
- Age range: 566.674 - 575.220 Ma (8.546 Myr)
- **Average sedimentation rate: ~0.69 cm/kyr** (405-kyr标定，2.8m/405kyr)
- Shuram CIE持续时间: 6.1 ± 0.2 Myr

### Initial Analysis (Wrong)
- Sedimentation rate: 4.5 cm/kyr (initial guess, ~6x too high)
- Cause: Short data range (38 m) + wrong COCO implementation
- **注意**: 旧记忆中的"45.9 cm/kyr"是完全错误的，实际约0.69 cm/kyr

### Lesson Learned
- Always cross-validate with published data before reporting
- 38 m of data is too short for reliable sedimentation rate estimation
- Use the published sedimentation rate as initial constraint, then refine

## Pitfalls

1. **Column name parsing**: Published Excel files often have multi-line headers, special characters, and inconsistent naming
2. **'/' as missing value**: Some authors use '/' instead of NaN for missing data
3. **Unit mismatch**: Published data may use different units (m³/kg vs SI vs 10⁻⁸ m³/kg)
4. **Depth reference**: Published depths may be relative to different datums (surface, boundary, core top)
5. **Age model**: Published ages may use different astronomical solutions (La04 vs La10a-d)
