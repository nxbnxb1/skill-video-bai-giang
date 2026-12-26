"""Dựng gói môi trường (Manim, XeLaTeX, phông, biểu tượng) trên Kaggle, làm MỘT lần cho mỗi tài khoản, khoảng 10-20 phút: python moi_truong.py [--theo]"""
from day_len import *
cells=[]
def ma(s): cells.append(dict(cell_type="code",metadata={"trusted":True},execution_count=None,outputs=[],source=s.strip().splitlines(keepends=True),id="o%d"%len(cells)))
ma('''
import os, subprocess, time, shutil, glob, sys
t0=time.time()
def sh(c,bat=True,im=False,duoi=3500):
    q=subprocess.run(c,shell=True,capture_output=True,text=True)
    if q.returncode and bat: raise RuntimeError(c+"\\n"+(q.stdout+q.stderr)[-duoi:])
    if not im: print("[%5.0fs] %s -> %d"%(time.time()-t0,c[:140],q.returncode),flush=True)
    return q
R="/tmp/mt"; os.makedirs(R,exist_ok=True); os.makedirs("/kaggle/working/thu",exist_ok=True); os.environ["MPLBACKEND"]="Agg"; os.environ["PYTHONWARNINGS"]="ignore"
sh("apt-get update -qq",False); sh("apt-get install -y -qq libcairo2-dev libpango1.0-dev pkg-config zstd fontconfig")
''')
ma('''
os.makedirs("/tmp/itl",exist_ok=True)
for g in ("https://mirror.ctan.org/systems/texlive/tlnet","https://ctan.math.illinois.edu/systems/texlive/tlnet","https://mirrors.mit.edu/CTAN/systems/texlive/tlnet"):
    if sh(f"curl -L -s -m 120 -o /tmp/itl/i.tgz {g}/install-tl-unx.tar.gz && tar xzf /tmp/itl/i.tgz -C /tmp/itl --strip-components=1",False).returncode==0: GUONG=g; break
open("/tmp/itl/p.txt","w").write("selected_scheme scheme-infraonly\\nTEXDIR /tmp/mt/tl\\nTEXMFLOCAL /tmp/mt/tl/texmf-local\\nTEXMFSYSCONFIG /tmp/mt/tl/texmf-config\\nTEXMFSYSVAR /tmp/mt/tl/texmf-var\\nTEXMFHOME /tmp/mt/tl/texmf-home\\nTEXMFVAR /tmp/mt/tl/texmf-uvar\\nTEXMFCONFIG /tmp/mt/tl/texmf-uconfig\\nbinary_x86_64-linux 1\\ntlpdbopt_install_docfiles 0\\ntlpdbopt_install_srcfiles 0\\ntlpdbopt_autobackup 0\\ninstopt_adjustpath 0\\n")
sh(f"cd /tmp/itl && perl ./install-tl --profile=p.txt --repository {GUONG} --no-interaction")
os.environ["PATH"]="/tmp/mt/tl/bin/x86_64-linux:"+os.environ["PATH"]
q=sh("tlmgr install collection-latex collection-latexrecommended collection-xetex",False); print(q.stderr[-500:])
for p in "standalone preview dvisvgm mathtools cancel xcolor doublestroke rsfs jknapltx mathabx wasysym wasy stmaryrd cm-super amsfonts babel-english babel-vietnamese esint bbm bbm-macros physics siunitx xecjk relsize".split(): 
    q=sh("tlmgr install "+p,False,True)
    if q.returncode: print("thiếu gói",p,q.stderr[-160:].strip())
print(sh("du -sh /tmp/mt/tl; which latex xelatex dvisvgm; dvisvgm --version").stdout)
''')
ma('''
sh("pip install -q uv"); os.environ["UV_PYTHON_INSTALL_DIR"]=R+"/py"
sh(f"uv venv -q --clear --python 3.12 {R}/ve"); q=sh(f"uv pip install --python {R}/ve/bin/python 'manim[typst]==0.22.1' matplotlib scipy imageio-ffmpeg==0.6.0 cvxpy fonttools",False); print(q.stderr[-900:])
P=R+"/ve/bin/python"
print(sh(f"{P} -c 'import manim,numpy,scipy,av,matplotlib,typst;print(manim.__version__,numpy.__version__,scipy.__version__,av.__version__,matplotlib.__version__)'",False).stdout)
os.makedirs(R+"/fonts",exist_ok=True)
for f in ("Regular","Italic","Medium","SemiBold","Bold","ExtraBold","MediumItalic","SemiBoldItalic"): sh(f"curl -L -s -f -m 60 -o {R}/fonts/BeVietnamPro-{f}.ttf https://github.com/google/fonts/raw/main/ofl/bevietnampro/BeVietnamPro-{f}.ttf",False,True)
MP=sh(f"{P} -c 'import matplotlib;print(matplotlib.get_data_path())'",im=True).stdout.strip(); sh(f"cp {MP}/fonts/ttf/DejaVuSans.ttf {MP}/fonts/ttf/DejaVuSans-Bold.ttf {R}/fonts/")
# biểu tượng phẳng Twemoji (CC-BY 4.0)
os.makedirs(R+"/icon",exist_ok=True); IC=dict(xe="1f697",xe_do="1f3ce",ten_lua="1f680",robot="1f916",nha="1f3e0",ve_tinh="1f6f0",tau="1f6a2",co_dich="1f3c1",bia="1f3af",cho="1f415",la_ban="1f9ed",may_bay="2708",truc_thang="1f681",bong_ro="1f3c0",rubik="1f9e9",nao="1f9e0",nguoi="1f9d1",thay="1f9d1-200d-1f3eb",hoc_tro="1f9d1-200d-1f393",tien="1fa99",dong_ho="23f1",canh_bao="26a0",dung="2705",sai="274c",bong_den="1f4a1",ghim="1f4cc",sach="1f4d6",kinh_lup="1f50d",xuc_xac="1f3b2",nui="26f0",cay="1f332",gio="1f32c",lua="1f525",tuyet="2744",hop="1f4e6",xe_tai="1f69a",xe_dap="1f6b2",thuyen="26f5",pin="1f50b",bieu_do="1f4c8",banh_rang="2699",mat_troi="2600",trai_dat="1f30d",trang="1f319",khoi_dong="25b6",cua="1f6aa",ghe="1fa91",tay="1f9be",mat="1f441",dien_thoai="1f4f1",may_tinh="1f4bb",tau_vu_tru="1f6f8",dau_hoi="2753",vuot="1f3c6",ca_phe="2615",ma_tran="1f9ee",thuoc="1f4cf",khoa="1f512",buoc_chan="1f463",cau_thu="26f9",tau_hoa="1f682",duong_ray="1f6e4")
hong=[]
for k,v in IC.items():
    if sh(f"curl -L -s -f -m 40 -o {R}/icon/{k}.svg https://raw.githubusercontent.com/jdecked/twemoji/main/assets/svg/{v}.svg",False,True).returncode: hong.append(k)
print("biểu tượng thiếu:",hong)
''')
ma('''
# đo tốc độ biên dịch
os.makedirs("/tmp/do",exist_ok=True); os.chdir("/tmp/do")
MO="\\\\documentclass[preview]{standalone}\\n\\\\usepackage{amsmath,amssymb,mathtools,xcolor}\\n"
open("a.tex","w").write(MO+"\\\\begin{document}\\n$\\\\displaystyle\\\\int_{t_0}^{t_f} g(x,\\\\dot x,t)\\\\,dt$\\n\\\\end{document}\\n")
F="\\\\usepackage{fontspec}\\n\\\\setmainfont{BeVietnamPro-Regular.ttf}[Path=/tmp/mt/fonts/,BoldFont=BeVietnamPro-Bold.ttf,ItalicFont=BeVietnamPro-Italic.ttf]\\n"
open("b.tex","w").write(MO+F+"\\\\begin{document}\\nPhần xê dịch $\\\\delta x$ là \\\\textbf{cả một hàm} theo thời gian, với mọi $\\\\delta x$ chấp nhận được\\n\\\\end{document}\\n")
for ten,l in (("latex","latex -interaction=batchmode a.tex"),("xelatex","xelatex -no-pdf -interaction=batchmode b.tex")):
    for _ in range(3): t=time.time(); q=sh(l,False,True); d=time.time()-t
    print(ten,q.returncode,"%.2fs"%d)
    if q.returncode: print(open(("a" if ten=="latex" else "b")+".log").read()[-1500:])
t=time.time(); q=sh("dvisvgm --no-fonts -o a.svg a.dvi",False,True); print("dvisvgm dvi %.2fs"%(time.time()-t),q.stderr[-200:]); t=time.time(); q=sh("dvisvgm --no-fonts -o b.svg b.xdv",False,True); print("dvisvgm xdv %.2fs"%(time.time()-t),q.stderr[-300:])
open("/tmp/do/ty.py","w").write("""
import typst,time
s='#set page(width:auto,height:auto,margin:0pt)\\\\n#set text(font:"Be Vietnam Pro",size:20pt)\\\\nPhần xê dịch $delta x$ là *cả một hàm* theo thời gian: $integral_(t_0)^(t_f) g(x, dot(x), t) dif t$'
open('/tmp/do/c.typ','w').write(s)
for i in range(3): t=time.time(); typst.compile('/tmp/do/c.typ',output='/tmp/do/c.svg',format='svg',font_paths=['/tmp/mt/fonts']); print('typst %.2f'%(time.time()-t))
""")
print(sh(f"{P} /tmp/do/ty.py",False).stdout)
''')
ma('''
os.makedirs("/tmp/thu",exist_ok=True)
open("/tmp/thu/t.py","w").write(r"""
from manim import *
import manimpango, glob, time
for f in glob.glob("/tmp/mt/fonts/*.ttf"): manimpango.register_font(f)
XE=TexTemplate(tex_compiler="xelatex",output_format=".xdv",documentclass=r"\\documentclass[preview]{standalone}",preamble=r"\\usepackage{amsmath,amssymb,mathtools,xcolor}\\usepackage{fontspec}\\setmainfont{BeVietnamPro-Regular.ttf}[Path=/tmp/mt/fonts/,BoldFont=BeVietnamPro-Bold.ttf,ItalicFont=BeVietnamPro-Italic.ttf]")
class A(Scene):
    def construct(self):
        self.camera.background_color="#0f1f2b"
        T0=time.time(); t=Text("Phép tính biến phân: số gia và xê dịch đường cong",font="Be Vietnam Pro",weight=BOLD,font_size=40).to_edge(UP); print("Text %.2f"%(time.time()-T0))
        T0=time.time(); m=MathTex(r"\\Delta J(x,\\delta x)","=",r"J(x+\\delta x)","-",r"J(x)",font_size=52); print("MathTex %.2f"%(time.time()-T0), [len(q) for q in m])
        T0=time.time(); v=Tex(r"Phần xê dịch ",r"$\\delta x$",r" là \\textbf{cả một hàm} theo thời gian, ",r"$\\dot x\\in\\mathbb{R}^n$",tex_template=XE,font_size=40).next_to(m,DOWN); print("Tex xelatex %.2f"%(time.time()-T0),[len(q) for q in v]); v[1].set_color(YELLOW)
        ax=Axes(x_range=[0,4,1],y_range=[0,3,1],x_length=6,y_length=2.6,axis_config=dict(include_tip=True)).shift(DOWN*2.2)
        c=ax.plot(lambda x:1+.5*np.sin(1.5*x),color=BLUE); d=ax.plot(lambda x:1+.5*np.sin(1.5*x)+.5*np.sin(np.pi*x/4),color=YELLOW)
        xe=SVGMobject("/tmp/mt/icon/xe.svg").scale(.5).to_corner(DR); 
        self.play(Write(t)); self.play(Write(m)); self.play(FadeIn(v)); self.play(Create(ax),Create(c),FadeIn(xe)); self.play(TransformFromCopy(c,d)); self.play(Indicate(m[2])); b=Brace(m[2],UP); self.play(GrowFromCenter(b)); self.wait(6)
""")
for q in ("l","h"):
    t=time.time(); o=sh(f"cd /tmp/thu && {P} -m manim render -q{q} --fps 30 --disable_caching --media_dir /tmp/thu/m{q} t.py A",False); print(q,"%.0fs"%(time.time()-t)); print(o.stdout[-2500:] if q=="l" or o.returncode else o.stdout[-300:]); print(o.stderr[-800:])
v=glob.glob("/tmp/thu/mh/videos/**/A.mp4",recursive=True)
if v:
    shutil.copy(v[0],"/kaggle/working/thu/A.mp4"); FF=sh(f"{P} -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())'",im=True).stdout.strip(); sh(f"{FF} -y -loglevel error -sseof -2 -i {v[0]} -frames:v 1 /kaggle/working/thu/A.png")
''')
ma('''
print(sh("ldd $(ls /tmp/mt/ve/lib/python3.12/site-packages/cairo/*.so) $(ls /tmp/mt/ve/lib/python3.12/site-packages/manimpango/*.so | head -2) | grep -v ':$' | awk '{print $1,$3}' | sort -u | head -60",False).stdout)
sh("rm -rf /tmp/mt/tl/texmf-dist/doc /tmp/mt/tl/tlpkg/backups /tmp/mt/tl/install-tl.log",False)
open("/kaggle/working/apt.txt","w").write("libcairo2-dev libpango1.0-dev pkg-config zstd fontconfig")
t=time.time(); sh("tar -I 'pigz -6' -cf /kaggle/working/mt.tar.gz -C /tmp mt"); print(sh("ls -la /kaggle/working; du -sh /tmp/mt").stdout, "%.0fs"%(time.time()-t)); print("XONG %.0fs"%(time.time()-t0))
''')
nb=dict(cells=cells,nbformat=4,nbformat_minor=5,metadata=dict(kernelspec=dict(display_name="Python 3",language="python",name="python3"),language_info=dict(name="python")))
for c in cells: compile("".join(c["source"]), "o", "exec")
ten = MT.split("/")[-1]; D = f"{S}/day/{ten}"; os.makedirs(D, exist_ok=True); json.dump(nb, open(D + "/nb.ipynb", "w"), ensure_ascii=False)
json.dump(dict(id=MT, title=ten.replace("-", " "), code_file="nb.ipynb", language="python", kernel_type="notebook", is_private=True, enable_gpu=False, enable_internet=True, dataset_sources=[], competition_sources=[], kernel_sources=[], model_sources=[]), open(D + "/kernel-metadata.json", "w"))
if "--theo" not in sys.argv:
    r = kg("kernels", "push", "-p", D); print((r.stdout + r.stderr).strip()[-600:])
    if "successfully" not in r.stdout + r.stderr: sys.exit("chưa đẩy được")
    time.sleep(30)
t = time.time()
while time.time() - t < 3600:
    s = kg("kernels", "status", MT).stdout
    if "COMPLETE" in s: print("môi trường đã sẵn sàng:", MT); break
    if "ERROR" in s or "CANCEL" in s: sys.exit("dựng môi trường lỗi:\n" + nhat_ky(ten))
    time.sleep(20)
else: sys.exit("quá một giờ chưa xong; xem trên kaggle.com rồi chạy lại với --theo")
