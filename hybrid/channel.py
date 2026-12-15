"""Illustrative narrow time-bin, Gaussian beam downlink. All angles in radians."""
from dataclasses import dataclass,asdict
from math import exp,expm1,pi,sin,sqrt
import numpy as np


@dataclass(frozen=True)
class Link:
    name: str = "clear"
    range_km: float = 500
    wavelength_nm: float = 850
    waist_m: float = .075
    aperture_m: float = .50
    zenith_optical_depth: float = .12
    elevation_deg: float = 65
    pointing_rms_urad: float = 1
    optical_efficiency: float = .72
    detector_efficiency: float = .60
    dark_per_second: float = 80
    background_per_second: float = 200
    gate_ns: float = 2
    rotation_rad: float = .012
    phase_flip: float = .001
    pulses_per_second: int = 4_000_000
    window_seconds: float = 1
    available: bool = True

    def probabilities(self):
        if min(self.range_km,self.wavelength_nm,self.waist_m,self.aperture_m,self.gate_ns,self.window_seconds)<=0:
            raise ValueError("geometry and integration time must be positive")
        if not 0<self.elevation_deg<=90 or not all(0<=x<=1 for x in
                (self.detector_efficiency,self.optical_efficiency,self.phase_flip)):
            raise ValueError("invalid link angle or probability")
        if min(self.pointing_rms_urad,self.dark_per_second,self.background_per_second,
               self.zenith_optical_depth,self.window_seconds,self.pulses_per_second)<0:
            raise ValueError("negative rate, duration or jitter")
        distance=self.range_km*1000
        radius=self.waist_m*sqrt(1+(distance*self.wavelength_nm*1e-9/(pi*self.waist_m**2))**2)
        effective=sqrt(radius**2+4*(distance*self.pointing_rms_urad*1e-6)**2)
        capture=-expm1(-2*(self.aperture_m/2)**2/effective**2)
        atmosphere=exp(-self.zenith_optical_depth/sin(np.deg2rad(self.elevation_deg)))
        signal=capture*atmosphere*self.optical_efficiency*self.detector_efficiency
        background=-expm1(-(self.dark_per_second+self.background_per_second)*self.gate_ns*1e-9)
        return signal,background

    def detections(self,rng,protocol):
        signal,background=self.probabilities()
        probability=signal+background-signal*background
        if protocol=="e91": probability*=.8  # local herald arm, no modeled background
        slots=int(self.pulses_per_second*self.window_seconds)
        emitted=slots if self.available else 0
        clicks=int(rng.binomial(emitted,probability))
        signal_fraction=signal*(1-background)/(signal+background-signal*background) if probability else 0
        return slots,emitted,clicks,signal_fraction,probability


def scenarios():
    from .evidence import SETTINGS
    return [Link(**values) for values in SETTINGS["scenarios"]]
