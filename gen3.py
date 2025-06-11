import random

letters = [
    r'\alpha', r'\beta', r'\gamma', r'\delta', r'\epsilon',
    r'\zeta', r'\eta', r'\theta', r'\iota', r'\kappa',
    r'\lambda', r'\mu', r'\nu', r'\xi', r'\varrho',
    r'\pi', r'\rho', r'\sigma', r'\tau', r'\upsilon',
    r'\phi', r'\chi', r'\psi', r'\omega', r'\Omega'
]

random.shuffle(letters)

for idx, letter in enumerate(letters):
    print(f"  {idx}/{letter},")
