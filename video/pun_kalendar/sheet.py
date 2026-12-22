import sys,glob
from PIL import Image
ts=sys.argv[2:]; out=sys.argv[1]
ims=[Image.open(f'stills/s_{float(t):.2f}.jpg').resize((405,720)) for t in ts]
cols=min(len(ims),4); rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*405,rows*720),'white')
for i,im in enumerate(ims): S.paste(im,((i%cols)*405,(i//cols)*720))
S.save(out,quality=88)
