"""City walkers Person_01 .. Person_36: everybody different, all in the Roblox avatar look. No clips file: the city code moves the joints itself."""
from avatar import *
from avatar import top, low, put, pair, K
PALE, PEACH, TAN, OLIVE, BROWN, DARK = 'ffe0c4', 'ffcfa0', 'eda277', 'c98d5e', '9a6340', '6b4128'
BLK, BRN, CHO, BLO, GIN, RED, GRY = '2b2522', '6b3f22', '4a2c1b', 'e8b95a', 'c4602b', '8a2f1f', 'c9ced8'
ALL = []
def walker(skin, shirt, pants, shoes, hr, fc, *deco, k=1.0, **kw):
    n = 'Person_%02d' % (len(ALL) + 1)
    def make():
        M = person(n, skin, shirt, pants, shoes, **kw); hr and hair(M, *hr); M.lash = kw.get('lash', True); face(M, None, *fc); [d(M) for d in deco]; M.k = round(K * k, 3); M.rest = {}; return M
    make.__name__ = n; ALL.append(make)
g = lambda M: glasses(M)
walker(PEACH, '3f8fe0', '3a4a78', WHITE, ('tousle', '7a4a2a'), ('happy', 'smile'), wears('ZipHood', '2b2f3a', False), lambda M: put(M, 'Hood', '2b2f3a', 'Torso', 'Cloth'), low='Jeans')
walker(BROWN, '1f2230', 'a8c4e6', WHITE, ('tousle', '5a3a26'), ('cool', 'smile'), beanie('23262e'), g, facemask('23262e'), wears('Tee', short=True), low='Ripped')
walker(PEACH, '23262e', '2f3340', '1c1a22', ('fringe', BLK), ('sly', 'smile'), hoodie('23262e'), headset('e8edf5'), low='Cargo')
walker(PALE, 'ff8fb8', 'f4f6fa', WHITE, ('long', BLO), ('happy', 'smile'), jacket('6f9fd8'), low='Slacks')
walker(DARK, 'e8b32e', '2f3b5a', 'e8453c', ('afro', BLK), ('happy', 'grin'), wears('Stripe', short=True), low='Jeans')
walker(TAN, 'f4f6fa', '3a3f4d', '4a2c1b', ('side', CHO), ('happy', 'smile'), lambda M: tie(M, '2f63c8'), lambda M: put(M, 'Bag', '6b4226', 'Hip'), low='Slacks')
walker(OLIVE, 'c8332f', '3a5a98', 'c9a06a', ('short', BLK), ('happy', 'grin'), wears('Flannel', short=False), beard(BLK), low='Jeans', boots=True)
walker(PEACH, 'b98ae0', '2b2f3a', WHITE, ('bun', RED), ('happy', 'smile'), wears('Knit', short=False), g, lambda M: put(M, 'Bag', 'f0d0a0', 'Hip'), low='Jeans')
walker(BROWN, '2f8f6a', 'd8c49a', WHITE, ('curly', CHO), ('wink', 'grin'), wears('Varsity', '1f7a4f', False), low='Slacks')
walker(PALE, '2b2f3a', '2b2f3a', '1c1a22', ('mohawk', '4fe06a'), ('angry', 'grin'), wears('Leather', '2b2d34', False), low='Ripped', boots=True)
walker(DARK, 'ff7a3c', '2b2f3a', 'ff7a3c', ('braids', BLK), ('happy', 'grin'), wears('Track', '2f3b8f', False), headband('ff7a3c'), low='Track')
walker(PEACH, '8c98a8', '4a5568', '3a2a20', ('balding', GRY), ('happy', 'smile'), wears('Knit', '7a8f6a', False), lambda M: mustache(M, GRY), g, flatcap('6e6452'), low='Slacks')
walker(TAN, 'ff5d6a', '2f4a8f', 'ffd23c', ('pony', BRN), ('happy', 'smile'), dress('ff5d6a'), skirt='ff5d6a')
walker(OLIVE, '3aa0d8', '2b3a5a', WHITE, ('spiky', BLK), ('happy', 'open'), wears('Star', short=True), pack('ff8a3c'), low='Shorts')
walker(PEACH, '3a4460', '3a4460', '1c1a22', ('side', BLK), ('cool', 'smile'), lambda M: lapels(M, '3a4460'), lambda M: put(M, 'Bag', '23262e', 'Hip'), low='Slacks')
walker(BROWN, 'ffd84a', 'e8edf5', WHITE, ('bob', BLK), ('lash', 'grin'), wears('Puffer', 'ffc42e', False), low='Slacks')
walker(PALE, '5a7fc4', 'c8b48a', '8a5a2a', ('tousle', GIN), ('freckle', 'smile'), wears('Shirt', short=False), g, bow('c8332f'), suspenders('6b4226'), low='Slacks')
walker(DARK, 'f4f6fa', '3f6fb5', 'e8453c', ('short', BLK), ('happy', 'grin'), wears('Number', 'e8343c', True), cap_('e8343c'), low='Shorts')
walker(PEACH, '6a4a9a', '2b2540', 'b98ae0', ('wavy', 'b05ae0'), ('lash', 'grin'), hoodie('8a5ac8'), headset('ff8fd0'), low='Ripped')
walker(TAN, 'e8dcc4', '7a6248', '6b4226', ('long', CHO), ('happy', 'smile'), coat('b98a58'), scarf('c8443c'), low='Jeans', boots=True)
walker(OLIVE, '4fae6a', '3a4a78', WHITE, ('cap', '2f7de0'), ('happy', 'grin'), wears('ZipHood', '4fae6a', False), lambda M: put(M, 'Hood', '4fae6a', 'Torso', 'Cloth'), low='Jeans')
walker(BROWN, 'fbfbf6', '2b2f3a', 'd8dde6', ('pony', BLK), ('happy', 'smile'), wears('Track', 'e84a8f', False), low='Track')
walker(PEACH, 'd8c8a8', '5a4a38', '3a2a20', ('bun', 'e4e6ee'), ('happy', 'smile'), dress('7a5a9a', 'e8dcf4', 1), g, scarf('e8dcf4'), skirt='7a5a9a', k=.95)
walker(PALE, '2f343f', 'c8ccd4', '2b2f3a', ('fringe', 'dfe6f2'), ('sleepy', 'smile'), wears('Tee', 'f4f6fa', True), shades(), jacket('2f343f'), low='Ripped')
walker(DARK, '2f63c8', '2b2f3a', '1c1a22', ('balding', BLK), ('cool', 'smile'), lambda M: lapels(M, '7a5a40'), beard(BLK), g, low='Slacks')
walker(TAN, '9ad8c8', '4a6fb0', WHITE, ('curly', RED), ('freckle', 'smile'), wears('Overall', 'ffe08a', True), low='Jeans')
walker(PEACH, 'e8edf2', 'd8b880', 'c9a06a', ('short', BLO), ('happy', 'open'), wears('Blouse', '3fb8c8', True), shades('1f3a5a', 'fbfbf6'), bucket('f2e4c0'), low='Shorts')
walker(OLIVE, '6e7f52', '5a5240', '4a3a28', ('short', BLK), ('happy', 'smile'), wears('Camo', short=False), pack('4f5f3a'), beanie('4a5238'), beard(CHO), low='Cargo', boots=True)
walker(BROWN, 'e85a9a', '3a2f5a', 'e85a9a', ('afro', '8a3a2a'), ('lash', 'grin'), wears('Star', short=True), low='Jeans')
walker(PEACH, 'f0a030', '4a5568', '8a5228', ('short', BRN), ('happy', 'grin'), wears('HiVis', short=False), hardhat('ffc42e'), low='Cargo', boots=True)
walker(PALE, 'b8d0f0', '2b3a5a', '2b2f3a', ('long', BLK), ('cat', 'smile'), wears('Hoodie', 'f4b8d0', False), lambda M: put(M, 'Hood', 'f4b8d0', 'Torso', 'Cloth'), ears('2b2522'), low='Shorts')
walker(DARK, '2f5a4a', '2b2f3a', WHITE, ('braids', CHO), ('happy', 'smile'), wears('Puffer', '3a8f78', False), pack('2b2f3a'), low='Cargo')
walker(TAN, 'fbfbf6', '4a5568', '2a1d1a', ('side', BRN), ('wink', 'grin'), wears('Chef', short=False), lambda M: put(M, 'Apron', '3a6f5a', 'Torso'), beret('3a6f5a'), low='Slacks')
walker(PEACH, 'e84a3c', '3f6fb5', WHITE, ('spiky', BRN), ('happy', 'open'), wears('Stripe', short=True), pack('3fa0e8'), low='Shorts', k=.74)
walker(BROWN, 'ffd84a', '8a5ac8', 'ff8fd0', ('pony', BLK), ('happy', 'open'), wears('Star', short=True), low='Jeans', k=.72)
walker(OLIVE, 'c8b48a', '8a7a5a', '5a3f28', ('long', GRY), ('happy', 'smile'), wears('Vest', '5a4a78', False), beard('dfe3ea'), strawhat, low='Slacks', k=.97)
