# Notes on my 2024 report

I’ve kept the [report](semester_project_report_2024.pdf) as I submitted it
in June 2024. In section 4 I suggested revisiting the camera background.
I did that in 2026 and describe the [new analysis](../README.md#effect-of-background-subtraction-on-the-rayleigh-length)
in the README.

## Two corrections to the original report

- **Abstract.** I mistyped both numbers. The values I calculated in section 3.2
  were 1.683 mm for the Rayleigh length and 5.76 µm for the waist.
- **Figures 11 and 12.** I used 60 nm in the plotting script and 62 nm in
  the text. This made the plotted radius about 2% too small.

## What changed in 2026

In section 4 I suggested that a detector limit could explain the flat part
of figure 10. I now think the integration box accounts for much of it.
Near the focus I summed over the same number of pixels in most images,
and the residual background dominated those sums.

With a local background estimate and a fixed box, I get a Rayleigh length
of 0.97 ± 0.12 mm and a waist of 4.37 µm. That gives a beam diameter of
8.7 µm at the focus, compared with 11.5 µm in my report. The beam is still
wider than the 4.5–5 µm droplets, so a droplet’s position in the beam
still matters for how much of it is illuminated.
