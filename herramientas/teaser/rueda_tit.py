import sys,os; from titulos import *; from montaje import DC; from rueda import codifica
def hace(n,N,f):
    os.makedirs(f'cuadros/{n}',exist_ok=True)
    for i in range(N):
        q=f'cuadros/{n}/{i+1:04d}'
        if not os.path.exists(q+'.png'): f(i/24,q+'.tmp.png'); os.replace(q+'.tmp.png',q+'.png')
    codifica(n); print('LISTA',n,flush=True)
c=Cartel(1536,644,16)
for n in('c1','c2','c3'): hace(n,int(round(DC[n]*24)),lambda t,f:c.cuadro(n,t,f))
c=Final(1536,644,16); hace('fin',int(round(DC['fin']*24)),lambda t,f:c.cuadro(t,f))
