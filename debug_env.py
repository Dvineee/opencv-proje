from app import templates

env = templates.env
print('GLOBAL KEYS:', list(env.globals.keys()))
for k, v in env.globals.items():
    print(k, type(v))
