"""Light versions for things the city repeats hundreds of times."""
from kit import *
from bld import new, STONE, WOOD, WHITE, INK, IRON, GLS, LIT, GOLD
G = ('2f8a3a', '3fa546', '62c452', '8fe06a')


def leafy(name, cols, clumps, th):
    M = new(name); M.b(-1.6, 1.6, 0, .45, -1.6, 1.6, 'a59c8a'); M.b(-.55, .55, .3, th, -.55, .55, '7a4a28')
    for x, y, z, r, h, t in clumps: M.b(x - r, x + r, y, y + h, z - r * .74, z + r * .74, cols[t]); M.b(x - r * .74, x + r * .74, y + .1, y + h + .2, z - r, z + r, cols[min(3, t + 1)] if t == 2 else cols[t])
    return M
def tree_a(): return leafy('TreeRound', G, ((0, 5, 0, 2.7, 1.9, 0), (0, 6.8, 0, 3.3, 2, 1), (.1, 8.7, 0, 2.5, 1.8, 2), (0, 10.5, 0, 1.4, 1, 3)), 5.4)
def tree_b(): return leafy('TreeTall', ('2a7a52', '37986a', '55b87e', '86d8a0'), ((0, 5.6, 0, 2, 2.4, 0), (0, 7.9, 0, 2.5, 3, 1), (0, 10.8, 0, 2, 2.4, 2), (0, 13.1, 0, 1.1, 1.4, 3)), 6)
def tree_c(): return leafy('TreeBlossom', ('d9649a', 'f082b0', 'ffa3c8', 'ffc9de'), ((-.6, 4.6, .4, 2.5, 1.7, 0), (.4, 6.2, 0, 3.4, 1.8, 1), (-.3, 7.9, .2, 2.5, 1.5, 2)), 5)
def lamp():
    M = new('LampPost'); M.b(-.8, .8, 0, .7, -.8, .8, IRON); M.b(-.22, .22, .6, 8.6, -.22, .22, IRON); M.b(-.7, .7, 8.5, 8.75, -.7, .7, IRON); M.b(-.5, .5, 8.7, 9.9, -.5, .5, LIT, mat='N'); M.b(-.6, .6, 8.7, 9.9, -.12, .12, IRON); M.b(-.12, .12, 8.7, 9.9, -.6, .6, IRON); M.b(-.85, .85, 9.9, 10.15, -.85, .85, IRON); M.b(-.4, .4, 10.1, 10.6, -.4, .4, GOLD)
    M.b(-1.5, 1.5, 6.6, 6.76, -.1, .1, IRON); M.m(.35, 1.4, 4.4, 6.6, -.06, .06, '3fa0e8'); return M
def wheels(M):
    for z in (-3.2, 3.2): M.cyl('x', (0, .95, z), 5.3, 1.9, '23262e'); M.cyl('x', (0, .95, z), 5.46, 1, 'd6dbe4')
def lights(M, y, z0, z1): M.m(1.3, 2.3, y, y + .55, z0 - .1, z0 + .2, 'fff6c8', mat='N'); M.m(1.4, 2.3, y, y + .5, z1 - .2, z1 + .1, 'ff3b30', mat='N')
def parked(name, col, kind):
    M = new(name); wheels(M); D = shade(col, .72); M.b(-2.7, 2.7, .7, 1.4, -5, 5, D); M.b(-2.7, 2.7, 1.3, 2.7, -4.8, 4.8, col); lights(M, 1.75, -4.8, 4.8); M.b(-2.8, 2.8, .75, 1.2, -5.2, -4.8, 'c9d0da'); M.b(-2.8, 2.8, .75, 1.2, 4.8, 5.2, 'c9d0da')
    if kind == 'sedan': M.b(-2.35, 2.35, 2.7, 4, -1.9, 2.9, GLS, mat='S'); M.b(-2.45, 2.45, 3.9, 4.25, -1.5, 2.5, col); M.b(-2.45, 2.45, 2.7, 4, .3, .7, col)
    if kind == 'van': M.b(-2.6, 2.6, 2.7, 5, -2.2, 4.7, col); M.b(-2.65, 2.65, 5, 5.3, -2.3, 4.7, WHITE); M.b(-2.3, 2.3, 3, 4.6, -2.35, -2.1, GLS, mat='S'); M.b(-2.66, 2.66, 3.1, 4.5, -1.8, .4, GLS, mat='S'); M.b(-2.66, 2.66, 3.1, 4.5, .9, 4, GLS, mat='S')
    if kind == 'pickup': M.b(-2.35, 2.35, 2.7, 4.2, -2.2, .4, GLS, mat='S'); M.b(-2.45, 2.45, 4.1, 4.45, -1.9, .4, col); M.b(-2.2, 2.2, 2.6, 2.75, .9, 4.5, INK); M.b(-1.6, 1.4, 2.7, 3.9, 1.4, 3.8, 'c98f4e')
    if kind == 'taxi': M.b(-2.35, 2.35, 2.7, 4, -1.9, 2.9, GLS, mat='S'); M.b(-2.45, 2.45, 3.9, 4.25, -1.5, 2.5, col); M.b(-1, 1, 4.2, 4.9, .1, .7, WHITE, mat='N'); M.b(-2.76, 2.76, 1.9, 2.2, -3, 3, INK)
    return M
def pk1(): return parked('ParkedSedan', 'e8534a', 'sedan')
def pk2(): return parked('ParkedVan', '3f8fd0', 'van')
def pk3(): return parked('ParkedPickup', '4fae6a', 'pickup')
def pk4(): return parked('ParkedTaxi', 'ffc42e', 'taxi')


ALL = [tree_a, tree_b, tree_c, lamp, pk1, pk2, pk3, pk4]
