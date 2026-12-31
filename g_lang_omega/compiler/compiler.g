# Declarative specimen in supported G_LANG syntax (not a self-hosted compiler).
# Demonstrates bounded typed functions, native arithmetic and control.
def add1(x:int)->int:
    return x+1
x=1
while x<3:
    x=add1(x)
return x
