"""Exploration log of the Poincare GloVe runs: every configuration tried on the two hierarchy worlds, printed without selection (several minutes on a CPU; the table of the final script is `poincare_glove_large.py`)."""
import sys
from multiprocessing import Pool

from poincare_glove_large import Config, line

SEEDS = 5
DEFAULT_LR = {"rsgd": 0.5, "rsgd_exp": 0.5, "radagrad": 0.1}


def job(args):
    world, cfg = args
    return line(world, cfg, SEEDS)


def stage_p1():  # optimizer x h x d x init, default learning rate, constant, 3000 steps
    for world in ["toy", "large"]:
        for h in ["sq", "cosh2"]:
            for d in [2, 5]:
                for opt in ["rsgd", "rsgd_exp", "radagrad"]:
                    for init in [1e-3, 0.1]:
                        lr = DEFAULT_LR[opt] * (0.1 if h == "cosh2" else 1)
                        yield world, Config("poincare", h=h, d=d, opt=opt, init=init, lr=lr)


def stage_p2():  # learning rate, cosine schedule and burn-in, 10000 steps, on the radagrad and rsgd runs
    for world in ["toy", "large"]:
        for h in ["sq", "cosh2"]:
            for opt in ["rsgd", "radagrad"]:
                for lr in [0.02, 0.1, 0.5, 2.0]:
                    yield world, Config("poincare", h=h, d=2, opt=opt, init=0.1, lr=lr * (0.1 if h == "cosh2" else 1), lr_end=0.001, burn=0.1, steps=10000)


def stage_p3():  # Euclidean controls (same loss, Euclidean distance, Adam)
    for world in ["toy", "large"]:
        for h in ["sq", "cosh2"]:
            for d in [2, 5, 10]:
                for lr in [0.02, 0.005]:
                    yield world, Config("euclid", h=h, d=d, opt="adam", init=0.1, lr=lr)


def stage_p4():  # more dimensions on the Poincare side
    for world in ["toy", "large"]:
        for h in ["sq", "cosh2"]:
            yield world, Config("poincare", h=h, d=10, opt="radagrad", init=0.1, lr=0.1 * (0.1 if h == "cosh2" else 1))
            yield world, Config("poincare", h=h, d=10, opt="rsgd", init=0.1, lr=0.5 * (0.1 if h == "cosh2" else 1))


if __name__ == "__main__":
    stages = {"1": stage_p1, "2": stage_p2, "3": stage_p3, "4": stage_p4}
    with Pool(4) as pool:
        for name in sys.argv[1:] or "1234":
            print(f"=== stage P{name}", flush=True)
            for out in pool.imap(job, list(stages[name]())):
                print(out, flush=True)
