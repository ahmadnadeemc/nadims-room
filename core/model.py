"""Builds the one authoritative room model every other output is derived from."""
from . import arch, joinery, furniture, tech, services, scenes
from .posture import posture, monitors
from .geom import Model
from .materials import library
from .params import resolve, PARAMS, OPTIONS, SLIDERS


def build_model(overrides=None):
    P = resolve(overrides)
    m = Model(P)
    arch.build(m)
    joinery.build(m)
    furniture.build(m)
    tech.build(m)
    services.build(m)
    return m


def model_json(overrides=None):
    m = build_model(overrides)
    P = m.P
    return {
        "units": "inch",
        "params": P,
        "paramMeta": PARAMS,
        "options": OPTIONS,
        "sliders": {k: list(v) for k, v in SLIDERS.items()},
        "materials": library(P),
        "parts": m.parts,
        "components": m.components,
        "lights": m.lights,
        "cables": m.cables,
        "outlets": m.outlets,
        "presets": scenes.PRESETS,
        "views": scenes.views(P),
        "camera": tech.camera_geometry(P),
        "listener": list(tech.LISTENER),
        "monitors": monitors(P),
        "posture": posture(P),
    }
