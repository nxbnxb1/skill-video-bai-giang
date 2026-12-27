"""Cách đọc chung cho mọi bài (từ riêng của một môn thì ghi vào "cach_doc" trong cau-hinh.json). DOC: tên riêng, thuật ngữ (nhiều cách viết thì máy thử hết, giữ bản nghe rõ nhất). CHU: chữ cái trong công thức."""
from cauhinh import CH
DOC = {
    # người
    "Newton": ("Newton", "Niu-tơn"), "Lagrange": ("La-grăng", "Lagrange", "La-gờ-răng"), "Hessian": ("Hét-xi-an", "Hessian"), "Taylor": ("Tay-lơ", "Taylor"), "Euler": ("Ơ-le", "Euler"),
    "Hamilton": ("Ha-min-tơn", "Hamilton"), "Jacobi": ("Gia-cô-bi", "Jacobi"), "Bellman": ("Ben-man", "Bellman"), "Pontryagin": ("Pông-tria-ghin", "Pontryagin"), "Riccati": ("Ri-ca-ti", "Riccati"),
    "Lyapunov": ("Li-a-pu-nốp", "Lyapunov"), "Markov": ("Mác-cốp", "Markov"), "Isaacs": ("Ai-dắc", "Isaacs"), "Gauss": ("Gao", "Gauss"), "LaSalle": ("La-xan", "LaSalle"), "Zermelo": ("Xéc-mê-lô", "Zermelo"),
    "Nelder Mead": ("Nen-đơ Mít", "Nelder Mead"), "Karush, Kuhn, Tucker": ("Ka-rút, Kun, Tắc-cơ", "Karush, Kuhn, Tucker"), "Karush–Kuhn–Tucker": ("Ka-rút, Kun, Tắc-cơ", "Karush, Kuhn, Tucker"),
    "Hermite–Simpson": ("Éc-mít Xim-sơn", "Hermite Simpson"), "Runge–Kutta": ("Rung-ơ Cút-ta", "Runge Kutta"), "Monte Carlo": ("Mông-tê Các-lô", "Monte Carlo"), "Rubik": ("Ru-bích", "Rubik"),
    "Craik": ("Crếch", "Craik"), "Schmidhuber": ("Smít-hu-bơ", "Schmidhuber"), "Kirk": ("Cớc", "Kirk"), "Stanford": ("Xten-phớt", "Stanford"),
    # viết tắt
    "KKT": "ca ca tê", "MPC": "em pê xê", "LQR": "eo quy rờ", "iLQR": "ai eo quy rờ", "DDP": "đê đê pê", "HJB": "hát di bê", "HJI": "hát di ai", "SCP": "ét xê pê", "MDP": "em đê pê", "OCP": "ô xê pê",
    "MRAC": "em-rắc", "MIAC": "mi-ắc", "TD": "tê đê", "DQN": "đê quy en", "TRPO": "tê e pê ô", "PPO": "pê pê ô", "A2C": "a hai xê", "A3C": "a ba xê", "KL": "ca eo", "LSTM": "eo ét tê em", "RvS": "rờ vê ét",
    "IRL": "ai a eo", "RL": "a eo", "GPU": "gờ pê u", "DP": "đê pê", "BC": "bê xê", "MC": "em xê", "BRS": "bê rờ ét", "BRT": "bê rờ tê", "QP": "quy pê", "LP": "eo pê", "PD": "pê đê", "PID": "pê i đê", "GP": "gờ pê",
    # thuật ngữ mượn
    "gradient": ("gradient", "gra-đi-ần"), "Gradient": ("Gradient", "Gra-đi-ần"), "zic zac": ("zích zắc", "dích dắc"), "hyperbolic": ("hai-pơ-bô-lích", "hyperbolic"), "véc tơ": "véc-tơ", "Véc tơ": "Véc-tơ", "vectơ": "véc-tơ",
    "collocation": ("cô-lô-cây-sừn", "collocation"), "bang-off-bang": "beng óp beng", "bang-bang": "beng beng", "solve_bvp": ("sôn bê vê pê", "solve bvp"), "Python": ("Pai-thân", "Python"), "parabol": ("pa-ra-bôn", "parabol"),
    "drone": ("đờ-rôn", "drone"), "robot": ("rô-bốt", "robot"), "Robot": ("Rô-bốt", "Robot"), "nơ ron": "nơ-ron", "nơron": "nơ-ron", "ma trận Q": "ma trận quy", "laser": "la-de", "mô men": "mô-men", "lôgarit": "lô-ga-rít", "logarit": "lô-ga-rít",
    "ALVINN": ("An-vin", "ALVINN"), "AlphaGo": ("An-pha Gâu", "AlphaGo"), "off-policy": ("óp pô-li-xi", "off policy"), "on-policy": ("on pô-li-xi", "on policy"), "Off-policy": ("Óp pô-li-xi", "Off policy"), "On-policy": ("On pô-li-xi", "On policy"),
    "camera": ("ca-mê-ra", "camera"), "video": ("vi-đê-ô", "video"), "DAgger": ("Đe-gơ", "DAgger"), "NVIDIA": ("En-vi-đi-a", "NVIDIA"), "Transformer": ("Tran-pho-mơ", "Transformer"), "flow matching": ("phâu mát-chinh", "flow matching"),
    "Diffusion Policy": ("Đíp-phiu-giần Pô-li-xi", "Diffusion Policy"), "entrôpi": "en-trô-pi", "entropy": ("en-trô-pi", "entropy"), "Sarsa": ("Xa-xa", "Sarsa"), "SARSA": ("Xa-xa", "Sarsa"), "Q-learning": ("Quy lơ-ning", "Q learning"),
    "Atari": ("A-ta-ri", "Atari"), "REINFORCE": ("Ri-in-pho", "REINFORCE"), "slide": ("xờ-lai", "slide"), "Slide": ("Xờ-lai", "Slide"), "log": ("lốc", "log"), "bi a": "bi-a", "PETS": ("Pét", "PETS"), "JEPA": ("Giê-pa", "JEPA"),
    "max": "mắc", "argmax": "ác mắc", "argmin": "ác min", "cos": "cốt", "tanh": "tang hai-pơ-bô-lích", "baseline": ("bết-lai", "baseline"), "actor-critic": ("ắc-tơ cờ-ri-tích", "actor critic"),
}
CHU = {"a": "a", "b": "bê", "c": "xê", "d": "đê", "e": "e", "f": "ép", "g": "gờ", "h": "hát", "i": "i", "j": "di", "k": "ca", "l": "lờ", "m": "em mờ", "n": "en nờ", "o": "ô", "p": "pê", "q": "quy", "r": "rờ", "s": "ét",
       "t": "tê", "u": "u", "v": "vê", "w": "vê kép", "x": "ích", "y": "i", "z": "dét"}
CHU.update({k.upper(): v for k, v in list(CHU.items())})
CHU.update({"L": "eo", "alpha": "an-pha", "Alpha": "An-pha", "epsilon": "ép-xi-lon", "delta": "đen-ta", "Delta": "Đen-ta", "lambda": "lam-đa", "Lambda": "Lam-đa", "mu": "muy", "Mu": "Muy", "pi": "pi", "tau": "tao",
            "gamma": "ga-ma", "Gamma": "Ga-ma", "theta": "thê-ta", "beta": "bê-ta"})
DOC.update({
    "Runge Kutta": ("Rung-ơ Cút-ta", "Runge Kutta"), "Hermite Simpson": ("Éc-mít Xim-sơn", "Hermite Simpson"), "Bayes": ("Bây-ét", "Bayes"), "Dirac": ("Đi-rắc", "Dirac"), "Kalman": ("Can-man", "Kalman"), "Pythagore": ("Pi-ta-go", "Pythagore"),
    "NLL": "en eo eo", "MSE": "em ét e", "MLE": "em eo e", "CoV": "xê ô vê", "PG": "pê gờ", "GPI": "gờ pê i", "CEM": "xê e em", "PMP": "pê em pê", "IDM": "i đê em", "VLA": "vê eo a", "SGD": "ét gờ đê", "IL": "i eo", "RLHF": "a eo hát ép",
    "GRPO": "gờ rờ pê ô", "NLOP": "en eo ô pê", "LOCP": "eo ô xê pê", "BVP": "bê vê pê", "PDE": "pê đê e", "ODE": "ô đê e", "NOC": "en ô xê", "SOC": "ét ô xê", "MoT": "em ô tê", "LLM": "eo eo em", "i.i.d.": "i i đê", "AI": "ây ai", "CNN": "xê en en",
})
DOC.update({"GDP": "gờ đê pê", "CPI": "xê pê i", "USD": "u ét đê", "WTO": "vê kép tê ô", "DNA": "đê en a", "RNA": "rờ en a", "ADN": "a đê en", "ARN": "a rờ en", "VAT": "vê a tê", "pH": "pê hát"})
DOC.update({k: tuple(v) if isinstance(v, list) else v for k, v in list(CH["phat_am"].items()) + list(CH["cach_doc"].items())})
for _k, _v in list(DOC.items()):                       # chữ mượn đứng đầu câu cũng phải đọc đúng
    if _k[:1].islower(): DOC.setdefault(_k[0].upper() + _k[1:], tuple(q[0].upper() + q[1:] for q in _v) if isinstance(_v, tuple) else _v[0].upper() + _v[1:])
