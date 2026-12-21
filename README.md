# Characteristics of an XUV laser beam in focus

For my MSc semester project at ETH Zurich, I wanted to find out how large
the XUV beam was at the focus compared with the helium droplets in Katharina
Kolatzki’s diffraction experiment. The droplets were 4.5–5 µm across. Depending
on where a droplet crossed the beam, only part of it might be illuminated.

<p align="center">
  <a href="report/semester_project_report_2024.pdf"><img src="report/title_page.png" alt="Cover of my semester project report" width="300"></a>
  <br>
  <em>Report as submitted in June 2024 (click to see PDF).</em>
</p>

In 2024 I estimated an upper bound of **11.5 µm** for the beam diameter.
In 2026 I went back to the same images to check how much the camera
background affected the result. My revised estimate is **8.7 µm**.

[My 2024 report](report/semester_project_report_2024.pdf) ·
[Notes on the report](report/CORRECTIONS.md)

## Measuring the focus

We moved the focusing mirror in steps of about 0.2 mm and recorded the spot on
a phosphor screen at each position. I overlaid the 21 runs to show how the
spot moved across the screen.

![Overlay of the 21 spots on the phosphor screen](results/overlay.png)

Each spot below is the average of 32 images. The offsets for runs 645–667
are relative to the focus from my 2026 fit.

![Beam spots from 900 µm before to 1300 µm beyond the fitted focus](results/spots.png)

I used the method Björn Senfftleben describes in his [PhD thesis][thesis]
(section 4.6.2, pp. 90–91). I assumed that the phosphor saturates and that
the light it emits scales with the illuminated area. The square root of
the integrated signal is then proportional to the beam radius. I fitted
the Gaussian beam model to estimate the focus position $z_0$ and the
Rayleigh length $z_R$.

$$w(z) = w_0\sqrt{1 + \left(\frac{z-z_0}{z_R}\right)^2}, \qquad w_0 = \sqrt{\frac{z_R\lambda}{\pi}}$$

I calculated the waist $w_0$ assuming an ideal Gaussian beam and a
wavelength of 62 nm. The beam contains several
harmonics, so this is an approximation.

## Effect of background subtraction on the Rayleigh length

In my report I attributed the nearly flat signal around the focus to a detector
limit. When I looked at the images again, I noticed that the background was
around 15,000 counts per pixel. I had subtracted only 3,000. I also let the
size of the integration box vary with the spot, so a larger box picked up more
background.

I repeated the fit using just the number of pixels in each box. That alone
gave a Rayleigh length of **1.74 mm**, close to the **1.68 mm** in my report.
The open squares on the left show the square root of the box area, rescaled
for comparison.

![Original fit and box area on the left, revised fit on the right](results/method_comparison.png)

For the fit on the right, I used all 32 shots per run instead of just the first.
I applied a 3 × 3 median filter to suppress defective pixels and summed the
signal in an 80 × 80 pixel box around each spot. For the background per pixel,
I used the median of a 15-pixel-wide border just outside the box.

| Analysis | Rayleigh length | Waist (radius) | Diameter at focus |
|---|---:|---:|---:|
| 2024 report | 1.68 mm | 5.76 µm | 11.5 µm |
| 2026 reanalysis | 0.97 ± 0.12 mm | 4.37 µm | 8.7 µm |

I kept the same 11 runs as in the report. I left out the outer positions
because the apertures may have clipped the beam, and run 653 because I
suspected a blemish on the screen.

The ±0.12 mm covers only the fit uncertainty. With box widths of 60, 80 and
100 pixels and different run selections, I got [Rayleigh lengths](results/fit_results.json)
between 0.90 and 1.21 mm. Including runs 669–675 with the 80-pixel box gave
1.20 mm.

<details>
<summary>Fit and calculated beam profile</summary>

![Square root of the integrated signal and Gaussian fit](results/focus_fit.png)

![Calculated beam envelope for a wavelength of 62 nm](results/beam_profile.png)

</details>

## Reproducing the results

From the repository root, run the following commands to repeat the fits from
[measurements.csv](results/measurements.csv) and regenerate the fit figures.

```bash
python -m pip install -r requirements.txt
python -m xuv_focus fit
```

To start from the camera images, download and unzip the
[21 HDF5 files](https://github.com/lauxj/xuv-focus-characterization/releases/download/data-2024/xuv_focus_raw_runs_635-675.zip)
(347 MiB). This command rebuilds the measurements, fits and all five figures
in `results/`.

```bash
python -m xuv_focus measure --data xuv_focus_raw_runs_635-675
```

The tests use synthetic images with a known Rayleigh length.

```bash
python -m pip install pytest
python -m pytest
```

## Acknowledgements

I did this project in Prof. Daniela Rupp’s Nanostructures and Ultrafast
X-Ray Science group at ETH Zurich. Katharina Kolatzki supervised my work
and recorded the data for her helium droplet experiment. Björn Senfftleben’s
notebooks helped me write the analysis code.

## Reference

Björn Senfftleben. [*Coherent diffractive imaging of electron dynamics in the attosecond domain*][thesis].
PhD thesis, Technische Universität Berlin, 2023. DOI [10.14279/depositonce-17407][thesis].

[thesis]: https://doi.org/10.14279/depositonce-17407
