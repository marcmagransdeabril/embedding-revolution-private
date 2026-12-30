"""Exploration log of the Word2Gauss runs: every configuration tried on the two hierarchy worlds, printed without selection (several minutes on a CPU; the table of the final script is `gaussian_world_large.py`)."""
import sys
from multiprocessing import Pool

from gaussian_world_large import Config, line
from utils import hierarchy_world_large

SEEDS = 5
REG = {"R0 loose": dict(lo=0.01, hi=100.0), "R1 var[0.1,5]": dict(lo=0.1, hi=5.0), "R2 var[0.1,5]+|mu|<=2": dict(lo=0.1, hi=5.0, norm=2.0)}


def job(args):
    world, cfg, extra = args
    from gaussian_world_large import run, fmt, WORLDS
    import gaussian_world_large as g
    if extra:
        g.WORLDS["large_" + extra[0]] = (hierarchy_world_large(*extra[1]), g.LARGE_PAIRS)
        world = "large_" + extra[0]
    if isinstance(world, tuple):  # (name, sentences) of a control world
        return line("large", cfg, SEEDS, world[1], world[0])
    return line(world, cfg, SEEDS)


def stage_a():
    for world in ["toy", "large"]:
        for energy in ["el", "kl_in", "kl_out"]:
            for d in [2, 5, 10]:
                for batch in ["full", "samp"]:
                    for reg in REG.values():
                        b = None if batch == "full" else (4 if world == "toy" else 20)
                        yield world, Config(energy, d=d, batch=b, **reg), None


def stage_b():
    for world in ["toy", "large"]:
        for energy in ["el", "kl_in", "kl_out"]:
            for pairs in ["sym", "fwd"]:
                for shared in [True, False]:
                    for neg in ["uniform", "unigram"]:
                        yield world, Config(energy, d=5, pairs=pairs, shared=shared, negatives=neg), None


def stage_c():  # frequency control: the sentences of the general words copied 1, 3, 6 times, and of the leaves 1, 3
    for energy in ["el", "kl_in", "kl_out"]:
        for gr in [1, 3, 6]:
            for lr in [1, 3]:
                yield "large", Config(energy, d=5), (f"leaf{lr}_gen{gr}", (lr, gr))


def stage_d():  # optimizer of the paper (AdaGrad) and a longer run
    for world in ["toy", "large"]:
        for energy in ["el", "kl_in", "kl_out"]:
            yield world, Config(energy, d=5, opt="adagrad", lr=0.1), None
            yield world, Config(energy, d=5, steps=10000), None


def stage_e():
    """Frequency and context-diversity controls for the configurations that gave the expected sign: separate context Gaussians (EL, -KL(context || word), also with forward pairs) and the shared EL at d = 2 with sampled sentences."""
    from gaussian_world_large import diversity_control
    from utils import HIERARCHY_WORLD_LARGE, TOY_CORPUS
    cfgs = [Config("el", d=5, shared=False), Config("kl_in", d=5, shared=False), Config("kl_in", d=5, shared=False, pairs="fwd"), Config("el", d=2, batch=20)]
    worlds = [(f"large leaf{lr} gen{gr}", hierarchy_world_large(lr, gr)) for lr in [1, 3] for gr in [1, 3, 6]]
    worlds += [("large div-control", diversity_control(HIERARCHY_WORLD_LARGE)), ("toy div-control", diversity_control(TOY_CORPUS, {"king", "queen", "sovereign"}))]
    for cfg in cfgs:
        for name, sents in worlds:
            c = cfg
            if "toy" in name and cfg.batch:
                c = Config("el", d=2, batch=4)
            yield (name, sents), c, None
    for cfg in [Config("el", d=d, shared=False) for d in [2, 10]] + [Config("kl_in", d=d, shared=False) for d in [2, 10]]:
        for world in ["toy", "large"]:
            yield world, cfg, None


if __name__ == "__main__":
    stages = {"A": stage_a, "B": stage_b, "C": stage_c, "D": stage_d, "E": stage_e}
    with Pool(6) as pool:
        for name in sys.argv[1:] or "ABCD":
            print(f"=== stage {name}", flush=True)
            for out in pool.imap(job, list(stages[name]())):
                print(out, flush=True)
