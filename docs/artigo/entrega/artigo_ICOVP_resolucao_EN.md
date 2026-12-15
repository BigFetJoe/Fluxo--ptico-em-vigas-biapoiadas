# Sensitivity of Video-Based Modal Analysis to Spatial Resolution and Illumination: Digital Downsampling Checked Against Optical Zoom

**João Manoel Borges de Souza**² [0009-0005-6539-3807], **Joelderson Gomes Cardim Monteiro**¹ [0009-0006-1894-2268], **Alexandre Luiz Amarante Mesquita**¹ [0000-0001-5605-8381] and **Leonardo Dantas Rodrigues**¹ [0000-0002-5502-1971]

¹ Graduate Program in Mechanical Engineering (PPGEM), Institute of Technology, Federal University of Pará, Belém, PA, Brazil
² Faculty of Mechanical Engineering (FEM), Institute of Technology, Federal University of Pará, Belém, PA, Brazil
Corresponding author: joao.manoel@itec.ufpa.br

**Abstract.** Illumination and the pixel-to-millimeter ratio act along the same causal chain in video-based vibration measurement: the first sets the edge contrast and, under automatic exposure, the sensor gain; the second sets how many pixels the displacement spans. This work quantifies how they affect the fundamental frequency and first mode shape of a notched simply supported steel beam (760 mm span), driven by a shaker and filmed in 4K at 119.88 fps under three illumination levels and two optical-zoom framings. The beam edge is located with subpixel precision in every image column, and modal parameters come from the singular value decomposition of the space-time displacement matrix. Resolution was reduced digitally by factors of 1 to 96. The frequency agreed with the driving-point FRF within 1.6% and was insensitive to resolution. Without smoothing, the mode shape stayed within 5% of its peak up to a 16-fold reduction and within 10% up to 24-fold, with the vibration spanning only 0.24–0.63 px, yet the MAC remained above 0.98 for differences of 24%, and the modal curvature was not measurable at any resolution. At the same scale, the real full-span framing was 3.8–9.4 times noisier than the digitally downsampled zoomed framing and missed the mode in two of three takes: digital downsampling gives upper bounds for a real camera.

**Keywords:** Video-Based Vibration Measurement, Subpixel Edge Detection, Spatial Resolution, Sensitivity Analysis, Structural Health Monitoring.

## 1 Introduction

Video-based modal analysis (VBMA) identifies the modal parameters of a structure — natural frequencies, damping ratios and mode shapes — from its motion recorded on video. Each tracked point or image column acts as a massless virtual sensor, so a single camera measures the response at hundreds or thousands of points at once, without contact or mass loading, and with a spatial density that contact instrumentation cannot reproduce [3–5]. Because damage alters the stiffness of a structure and hence its modal parameters, VBMA is attractive for structural health monitoring (SHM) [1]: frequencies are global indicators, whereas the mode shape and, above all, its curvature carry the local information needed to locate damage [2].

A VBMA chain has four stages [3–5]: acquisition, in which camera, lens, framing, frame rate and illumination set the pixel-to-millimeter ratio, the sampling rate and the image noise; motion extraction, in which displacements are measured in every frame, for instance by target tracking, digital image correlation, optical flow or, for slender structures, subpixel edge detection [8]; scaling and assembly of a space-time displacement matrix; and modal identification, by spectral methods or decompositions such as the proper orthogonal decomposition [11].

Each stage adds uncertainty, and acquisition constrains all the others. The pixel-to-millimeter ratio sets how many pixels a displacement spans, and illumination sets the edge contrast and, with automatic exposure, the sensor gain; together they determine the uncertainty of the subpixel edge position, which propagates to the modal parameters. In the field, this ratio is a design decision: framing the whole structure is fast, whereas zooming in gains resolution at the cost of several takes [6]. Frame rate and resolution have been examined with edge-based tracking [7], and full-field mode shapes have been obtained from subpixel edges [8], but results are usually judged by frequencies and the MAC, which is insensitive to local differences [9], and resolution is often lowered digitally without checking it against an actual change of framing.

This work therefore proposes a sensitivity analysis of VBMA to spatial resolution and illumination: it quantifies how much resolution is needed to estimate the fundamental frequency and the first mode shape of a notched beam from video, assesses the mode shape with unsmoothed point-wise metrics, and checks digital downsampling against optical zoom.

## 2 Methodology

### 2.1 Experimental Apparatus

The specimen is a steel beam simply supported over a 760 mm span, with a 24 mm × 5.6 mm cross-section (5.6 mm seen by the camera) and a 2 mm deep transverse notch across the width of its top face at x ≈ 703 mm (137 mm from the right support) (Fig. 1). It was driven by a Brüel & Kjær 4809 shaker through a stinger. A Type 8001 impedance head and a PULSE 3560-C system recorded the driving-point force and acceleration, from which the H1 FRF was computed in 0.125 Hz lines. A Sony PXW-Z200 camera on a tripod filmed the beam in 3840 × 2160 px at 119.88 fps (H.264, 8 bit), and an LED floodlight provided the added illumination.

**[PENDING: photos of the apparatus — beam and supports, shaker with stinger and impedance head, camera and LED floodlight]**

**Fig. 1.** Experimental apparatus. [PENDING: caption]

### 2.2 Tests

The beam was excited with white noise (0–800 Hz) or a 20 Hz sine and filmed under three illumination levels: no added light, medium and high light from the floodlight. Exposure was automatic, with gains of 0–21 dB and apertures of f/2.8–f/8 according to the light. Two framings were used, with mid-span at the image center: the full span (0.256 mm/px) and an optical zoom on the central 183 mm (0.0476 mm/px), about 5.4 times more pixels per millimeter. The zoom was confirmed to be optical by the spatial correlation of the temporal noise over a static background, 0.42–0.44 at 1 px and null beyond 2 px in both framings, whereas a 5× digital enlargement would extend it to about 5 px. Table 1 lists the clips; none has an accelerometer in view, and the notch lies outside both analyzed fields.

**Table 1.** Video clips by framing, excitation and illumination.

| Framing | Excitation | No added light | Medium light | High light |
|---|---|---|---|---|
| Zoomed | 20 Hz sine | C1322 | C1323 | C1324 |
| Zoomed | White noise | C1319 | C1320 | C1321 |
| Full span | White noise | C1315 | C1316 | C1317 |

### 2.3 Processing and Resolution Reduction

After discarding the first 5 s, each frame is converted to grayscale, cropped to a region of interest whose top lies just above the beam edge, smoothed by a 5 × 5 Gaussian filter and differentiated by the vertical Sobel operator, in floating point. In every second column, the edge is the first local maximum of |G_y| above a threshold, from the top, refined to subpixel precision by the vertex of the parabola through it and its neighbors, Eq. (1):

$$y = m + \frac{g_{-1} - g_{+1}}{2\,(g_{-1} - 2g_0 + g_{+1})} . \qquad (1)$$

where m is the row of the maximum and g₋₁, g₀ and g₊₁ are |G_y| at rows m − 1, m and m + 1. On synthetic edges, the error was below 0.003 px without blur and 0.03–0.08 px with an optical blur of σ = 1–3 px [10]. After removing each column's mean and linear trend, the singular value decomposition of the time × space matrix [11] gives a temporal signal, whose Hann-windowed spectrum with an interpolated peak yields the frequency, and a spatial vector, scaled by the Hilbert envelope of the temporal signal, which yields the mode shape in millimeters; the scale comes from the 5.6 mm beam height.

Each cropped frame is downsampled by r ∈ {1, 2, 4, 5.2, 8, 16, 24, 32, 48, 64, 96} by area averaging — each r × r block becomes one 8-bit pixel, as in a sensor with larger pixels — with the field of view unchanged (Fig. 2). The filters and the column step are kept in pixels of the reduced image, emulating a lower-resolution camera processed in the same way, and detected positions are mapped back to original pixels, so that the scale and the position along the span do not depend on r. The factor r = 5.2 brings the zoomed framing to the scale of the full-span one.

![](figuras/Fig1_reduction_example.png)

**Fig. 2.** The same portion of the beam (clip C1322) at r = 1, 8, 32 and 64.

Each clip is compared with itself at r = 1. Because smoothing and the MAC hide local differences, the mode shape is assessed unsmoothed, at the same positions: by its RMS difference to r = 1, relative to the peak; by its noise, from the shapes of the two halves of the record; by the residual per column after the first component; and by the curvature noise, from the second difference of the half-record shapes, relative to the peak modal curvature A(π/L)².

## 3 Results and Discussion

### 3.1 Frequency

In the full-span takes, the driving-point FRF gave f₁ = 21.94–21.97 Hz. The video gave 21.744 and 21.616 Hz in the zoomed clips C1319 and C1321, recorded 10–18 min later, and 21.658 Hz in C1315, recorded together with the FRF (band-pass filtered, Sect. 3.4): 0.9–1.6% below, against spectral resolutions of 0.3% (video) and 0.6% (FRF). The 20 Hz sine appeared at 20.000 Hz, which confirms the video time base. An Euler–Bernoulli model with ideal supports and nominal properties (L = 760 mm, E = 200 GPa, ρ = 7850 kg/m³) gives 22.2 Hz, 1.1% above the FRF; the FRF remains the frequency reference because it measures the actual set-up. The frequency was insensitive to resolution, changing by at most 0.008 of the spectral resolution Δf up to r = 48 and 0.074 Δf up to r = 96 (Fig. 3a), and is therefore no criterion for choosing resolution.

![](figuras/Fig2_frequency_shape_vs_r.png)

**Fig. 3.** (a) Frequency change relative to the spectral resolution Δf and (b) RMS difference of the unsmoothed mode shape, both with respect to r = 1, zoomed clips; dotted line: 5% of the peak.

### 3.2 Mode Shape, MAC and Curvature

The unsmoothed mode shape stayed within 5% of its peak up to r = 16 in all clips and within 10% up to r = 24 (Table 2, Fig. 3b), with the vibration spanning 0.24–0.63 px of the analyzed image; it then degraded quickly, to 11–24% at r = 32 and 40–55% at r = 48. Amplitudes of several pixels were thus unnecessary here: the decomposition combines 1561–1861 frames and tens of columns, and the error of individual positions averages out. Since the column step is kept in pixels, the number of columns also falls with r, from 1920 at r = 1 to 60 at r = 32, so part of the degradation may come from fewer columns rather than from edge precision; the two effects were not separated here. Part of the difference at small r is noise of the reference itself (half-record shape noise of 0.2–2.8% of the peak). Clip C1320 was excluded, since its first component was a slow drift (0.03 Hz) at every r.

**Table 2.** Largest reduction factor with |Δf| < Δf and shape difference within 5% and 10% of the peak, with the vibration amplitude in the analyzed image.

| Clip | Excitation, light | f at r = 1 (Hz) | ≤ 5%: r (amplitude) | ≤ 10%: r (amplitude) | Difference at r = 32 / 48 |
|---|---|---|---|---|---|
| C1322 | sine, none | 20.000 | 24 (0.42 px) | 24 (0.42 px) | 11% / 44% |
| C1323 | sine, medium | 20.000 | 16 (0.63 px) | 24 (0.44 px) | 20% / 51% |
| C1324 | sine, high | 20.001 | 24 (0.46 px) | 24 (0.46 px) | 17% / 49% |
| C1319 | noise, none | 21.744 | 16 (0.35 px) | 24 (0.24 px) | 12% / 40% |
| C1321 | noise, high | 21.616 | 16 (0.46 px) | 24 (0.33 px) | 24% / 55% |

The MAC did not detect these differences: with respect to r = 1, it was 0.984–0.996 at r = 32, for RMS differences of 11–24%, and 0.92–0.98 at r = 48, for 40–55% (Fig. 4) — all "consistent" by the usual MAC > 0.9 criterion. A Savitzky–Golay filter [12] with a window fixed in columns, used in an earlier version of the processing, aggravated this, since its window grows from 4.9 mm at full resolution to 155 mm, 85% of the field, at r = 32: smoothed shapes and the MAC suggested that the shape held up to r = 32. The filter was therefore removed, and no mode shape in this work is smoothed. The curvature noise exceeded the peak modal curvature at every resolution, from 9 × 10³–5 × 10⁵ times at r = 1 to 1.3–32 times at r = 96 (Fig. 5): the first-mode curvature over the central 183 mm is small (about 7 × 10⁻⁶ mm⁻¹ for 0.5 mm of amplitude), so a resolution sufficient for frequency and mode shape does not ensure curvature-based damage detection.

![](figuras/Fig3_MAC_vs_difference.png)

**Fig. 4.** MAC with respect to r = 1 versus RMS difference of the unsmoothed mode shape; dotted line: MAC = 0.9.

![](figuras/Fig4_curvature_noise.png)

**Fig. 5.** Curvature noise relative to the peak modal curvature A(π/L)²; dotted line: ratio of 1.

### 3.3 Illumination

At full resolution, the lack of light lowered the explained variance of the first component to 90.6% (sine) and 61.9% (white noise), against 99.7% and 98.9% with high light, and raised the residual per column from 0.010–0.020 to 0.062–0.087 mm. These clips were recorded with 19–21 dB of gain by the automatic exposure, which amplifies the sensor noise about 9–11 times; the noise makes the detected edge jitter independently in each column and frame, which the first component does not capture. At r = 2 their explained variance rose to 98.8–98.9% and the residual fell to 0.011–0.023 mm: averaging 2 × 2 pixels removes most of the sensor noise, and frequency and mode shape did not depend on illumination within the valid range. With automatic exposure, the effect of light is that of the gain used to compensate for it. At full resolution with high gain, background noise above the beam also exceeded the detection threshold, which is why the region of interest starts just above the edge.

### 3.4 Digital Versus Physical Reduction

At r = 5.2 the zoomed framing has nearly the scale of the full-span one (0.248 vs. 0.256 mm/px). Because the unfiltered first component was a slow drift in the three full-span clips (and in C1320), both framings were band-pass filtered (5–50 Hz, 4th-order Butterworth, zero phase) for this comparison only (Table 3, Fig. 6). Digital reduction predicted a clean measurement — the mode found in all three zoomed clips, with peak SNR of 34–37 dB — that the real full-span framing did not reproduce: without added light it found the same mode with a 10 dB lower SNR, and with medium and high light it did not find it. Its residual per column was 3.8–9.4 times that of the downsampled zoom. Area averaging removes noise that a camera with fewer pixels per millimeter does not, so the factors of Table 2 are upper bounds for a real camera. As the takes differ in vibration amplitude and exposure, the comparison relies on the residual in millimeters, which does not depend on the modal amplitude.

**Table 3.** Full span at r = 1 versus zoom at r = 5.2 (same scale), band-pass filtered.

| Light | Case (clip) | f (Hz) | Peak SNR (dB) | Residual per column (mm) |
|---|---|---|---|---|
| none | full span (C1315) | 21.66 | 27.0 | 0.029 |
| none | zoom, r = 5.2 (C1319) | 21.78 | 36.9 | 0.0078 |
| medium | full span (C1316) | 7.73 (not the mode) | 8.5 | 0.025 |
| medium | zoom, r = 5.2 (C1320) | 21.54 | 34.4 | 0.0027 |
| high | full span (C1317) | 8.08 (not the mode) | 10.5 | 0.075 |
| high | zoom, r = 5.2 (C1321) | 21.54 | 35.5 | 0.0085 |

![](figuras/Fig5_physical_validation.png)

**Fig. 6.** First filtered component along the span: full span at r = 1 and zoom at r = 5.2; shaded: common segment.

## 4 Conclusion

The first-mode frequency measured by video agreed with the driving-point FRF within 1.6% and was insensitive to resolution, so it is no criterion for choosing it. Without smoothing, the mode shape stayed within 5% of its peak up to a 16-fold reduction and within 10% up to 24-fold, with the vibration spanning 0.24–0.63 px of the analyzed image; the amplitude in pixels, rather than the reduction factor, is the quantity more likely to transfer to other setups. The MAC and smoothing hid differences of tens of percent, so mode shapes intended for SHM should be compared point by point and unsmoothed, and the modal curvature was not measurable at any resolution. Under automatic exposure, lack of light acted through the sensor gain and mattered only at full resolution. At the same scale, a real framing with fewer pixels per millimeter was 3.8–9.4 times noisier than digital downsampling and missed the mode in two of three takes, so digitally reduced resolutions are upper bounds and a physical check is needed before specifying equipment. These results refer to the first mode, the central segment of one notched laboratory beam and shaker excitation; an absolute displacement reference, a known local anomaly introduced in the images to test damage detectability, and fixed manual exposure are the next steps.

## References

1. Doebling SW, Farrar CR, Prime MB, Shevitz DW (1996) Damage identification and health monitoring of structural and mechanical systems from changes in their vibration characteristics: a literature review. Report LA-13070-MS, Los Alamos National Laboratory, Los Alamos.
2. Pandey AK, Biswas M, Samman MM (1991) Damage detection from changes in curvature mode shapes. J Sound Vib 145(2):321–332.
3. Baqersad J, Poozesh P, Niezrecki C, Avitabile P (2017) Photogrammetry and optical methods in structural dynamics: a review. Mech Syst Signal Process 86:17–34.
4. Dong CZ, Catbas FN (2021) A review of computer vision-based structural health monitoring at local and global levels. Struct Health Monit 20(2):692–743.
5. Feng D, Feng MQ (2018) Computer vision for SHM of civil infrastructure: from dynamic response measurement to damage detection – a review. Eng Struct 156:105–117.
6. Zhuang Y, Chen W, Jin T, Chen B, Zhang H, Zhang W (2022) A review of computer vision-based structural deformation monitoring in field environments. Sensors 22(10):3789.
7. Azouz Z, Honarvar Shakibaei Asli B, Khan M (2024) Potential of non-contact dynamic response measurements for predicting small size or hidden damages in highly damped structures. Sensors 24(18):5871.
8. Kong X, Yi J, Wang X, Luo K, Hu J (2023) Full-field mode shape identification based on subpixel edge detection and tracking. Appl Sci 13(2):747.
9. Allemang RJ (2003) The modal assurance criterion – twenty years of use and abuse. Sound Vib 37(8):14–23.
10. Fisher RB, Naidu DK (1996) A comparison of algorithms for subpixel peak detection. In: Sanz JLC (ed) Image Technology, pp. 385–404. Springer, Berlin.
11. Kerschen G, Golinval JC, Vakakis AF, Bergman LA (2005) The method of proper orthogonal decomposition for dynamical characterization and order reduction of mechanical systems: an overview. Nonlinear Dyn 41:147–169.
12. Savitzky A, Golay MJE (1964) Smoothing and differentiation of data by simplified least squares procedures. Anal Chem 36(8):1627–1639.
