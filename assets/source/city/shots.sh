# bash shots.sh sheet scene "eye" "at" lens [scene "eye" "at" lens ...] : renders one after the other (the PC likes that better), one sheet
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O=$1; shift; i=0; rm -f out/_s*.png
while [ $# -gt 0 ]; do i=$((i+1)); "$B" -b --factory-startup --python view.py -- out/$1.pkl out/_s$i.png "$2" "$3" $4 1500 750 2>&1 | grep "Error" | head -5; shift 4; done
$PY -c "
from PIL import Image
n=$i; m=Image.new('RGB',(1500,750*n)); [m.paste(Image.open('out/_s%d.png'%(k+1)).convert('RGB'),(0,750*k)) for k in range(n)]; m.save('out/$O.png')"
