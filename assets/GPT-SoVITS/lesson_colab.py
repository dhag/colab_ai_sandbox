"""GPT-SoVITS 日本語実習用の起動補助。公式の学習・推論処理は変更しない。"""
import os
import re
import shutil
import subprocess
from pathlib import Path

WORK = Path("/content/gpt_sovits_lesson")
ROOT = WORK / "GPT-SoVITS"
CONDA = WORK / "miniforge"
ENV = CONDA / "envs" / "gsv"
PYTHON = ENV / "bin/python"
REV = "6d51ffceafbf240145619af4c92408a6e54b7924"
UPSTREAM = "https://github.com/bilibili/GPT-SoVITS.git"
FORK = "https://github.com/dhag/GPT-SoVITS.git"

TRAIN_HELP = """# GPT-SoVITS 日本語実習：モデルの学習
**最初に読むこと**：本人の音声、または本人から明示的な許可を得た音声だけを使う。URLやパスワードを他人に教えない。個人情報の入った音声を入力しない。

1. タブ0：音声の分割 → 日本語の文字起こし → 文字起こしの確認と修正。BGMのない録音を1～3分程度、数秒の文ごとに用意する。
2. タブ1：実験名を入力し、モデルのバージョンを **v2** にする。音声ファイルのフォルダと文字起こしの .list を指定し、データのフォーマットを一括処理する。
3. SoVITSとGPTの両方を学習する。初回はエポック数を少なくし、メモリ不足ならバッチサイズを減らす。
4. 学習した .pth と .ckpt を保存する。Colabのランタイムを終了すると作業データは消える。
"""
INFER_HELP = """# GPT-SoVITS 日本語実習：音声合成
**最初に読むこと**：本人の音声、または本人から明示的な許可を得た音声だけを使う。URLやパスワードを他人に教えない。

1. GPTとSoVITSのモデルを選ぶ。学習なしならv2のベースモデル、学習済みなら対応する .ckpt と .pth の組を選ぶ。
2. 3～10秒の参照音声をアップロードし、実際に話している文章を入力する。参照音声の言語は日本語を選ぶ。
3. 合成したい文章を入力し、合成対象の言語も日本語にする。その他の設定は最初は初期値のままでよい。
4. 合成ボタンを押して試聴し、音声プレーヤーからWAVを保存する。参照文章と合成文章は別物である。
"""

def run(*args, cwd=None, env=None):
    subprocess.run([str(a) for a in args], cwd=cwd, env=env, check=True)

def runtime_env(extra=None):
    e = os.environ.copy()
    e.update({"PATH": str(ENV/"bin")+":"+str(CONDA/"bin")+":"+e["PATH"],
              "PYTHONPATH": str(ROOT)+":"+str(ROOT/"GPT_SoVITS"),
              "language":"ja_JP", "TERM":"xterm", "version":"v2",
              "NLTK_DATA":str(ENV/"nltk_data")})
    e.update(extra or {})
    return e

def patch_ui():
    # 上流の日本語翻訳を利用し、教育用の説明と共有時の認証を追加する。
    # 固定コミットの既知の行にだけ挿入し、構造が変わった場合は停止する。
    marker = "# GSV_LESSON_HELP"
    anchor = 'with gr.Blocks(title="GPT-SoVITS WebUI", analytics_enabled=False, js=js, css=css) as app:\n'
    for rel, help_text in [("webui.py",TRAIN_HELP),("GPT_SoVITS/inference_webui.py",INFER_HELP)]:
        p = ROOT/rel
        s = p.read_text(encoding="utf-8")
        if marker not in s:
            if s.count(anchor)!=1:
                raise RuntimeError("WebUIの構造が変わった: "+rel)
            s=s.replace(anchor,anchor+"    "+marker+"\n    gr.Markdown("+repr(help_text)+")\n")
            if rel=="webui.py":
                old='os.environ["version"] = version = "v2Pro"'
                if old not in s:
                    raise RuntimeError("既定モデルの設定が変わった")
                s=s.replace(old,'os.environ["version"] = version = "v2"',1)
            compile(s,str(p),"exec")
            p.write_text(s,encoding="utf-8")
    # サブ画面も含め、Gradioの共有URLを認証なしで公開しない。
    for rel in ["webui.py","GPT_SoVITS/inference_webui.py",
                "GPT_SoVITS/inference_webui_fast.py","tools/subfix_webui.py","tools/uvr5/webui.py"]:
        p=ROOT/rel
        if not p.is_file(): continue
        s=p.read_text(encoding="utf-8")
        if "# GSV_LESSON_AUTH" in s: continue
        # launch() にある server_name の行を対象にする
        pat=r'(?m)^([ \t]*)server_name\s*=\s*["\x27]0\.0\.0\.0["\x27]\s*,[ \t]*$'
        def insert(m):
            indent=m.group(1)
            return m.group(0)+"\n"+indent+"auth=(__import__('os').environ['GSV_LESSON_USER'], __import__('os').environ['GSV_LESSON_PASS']),  # GSV_LESSON_AUTH"
        new,n=re.subn(pat,insert,s)
        if not n:
            if rel=="GPT_SoVITS/inference_webui_fast.py":
                # 高速推論画面を使用しない。後述の学習UIでも非選択とする。
                continue
            raise RuntimeError("認証の挿入位置が見つからない: "+rel)
        compile(new,str(p),"exec")
        p.write_text(new,encoding="utf-8")
    print("日本語の実習説明を追加した。")

def setup(use_fork=False):
    if not shutil.which("nvidia-smi"):
        raise RuntimeError("GPUランタイムを選択する。")
    run("nvidia-smi")
    WORK.mkdir(exist_ok=True)
    source=FORK if use_fork else UPSTREAM
    if not ROOT.exists():
        run("git","clone",source,ROOT)
    else:
        current=subprocess.check_output(["git","-C",str(ROOT),"remote","get-url","origin"],text=True).strip()
        if current!=source:
            raise RuntimeError("既存のclone元が異なる。モデルを保存してから削除セルを実行し、再度準備する。")
    run("git","-C",ROOT,"cat-file","-e",REV+"^{commit}")
    # 作業中の変更は維持する。異なる版を混在させない。
    current=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
    if current!=REV:
        run("git","-C",ROOT,"checkout","--detach",REV)
    patch_ui()
    ready=WORK/(".installed_"+REV)
    if not (CONDA/"bin/conda").exists():
        installer=WORK/"miniforge.sh"
        run("wget","-q","-O",installer,"https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh")
        run("bash",installer,"-b","-p",CONDA)
        installer.unlink()
    if not PYTHON.exists():
        run(CONDA/"bin/conda","create","-y","-n","gsv","python=3.10","pip")
    if not ready.exists():
        print("公式インストーラーでライブラリと事前学習モデルを取得する。")
        # 公式のColabと同じCUDA 12.6用インストーラーを使用する。
        run(CONDA/"bin/conda","run","--no-capture-output","-n","gsv","bash","install.sh","--device","CU126","--source","HF",
            cwd=ROOT,env=runtime_env())
        run(PYTHON,"-c","import torch, gradio, pyopenjtalk; assert torch.cuda.is_available(); print(torch.__version__,torch.cuda.get_device_name(0)); print(pyopenjtalk.g2p('こんにちは'))",cwd=ROOT,env=runtime_env())
        ready.touch()
    print("実行環境の準備が完了した。")

def launch(mode, user, password):
    if not (WORK/(".installed_"+REV)).is_file():
        raise RuntimeError("先に環境を準備する。")
    if not user or len(password)<12:
        raise ValueError("12文字以上のパスワードを指定する。")
    script={"train":"webui.py","infer":"GPT_SoVITS/inference_webui.py"}[mode]
    print("生成された共有URLを開き、表示された認証画面でログインする。URLとパスワードは共有しない。")
    print("終了するにはセル左の停止ボタンを押す。")
    run(PYTHON,"-u",script,"ja_JP",cwd=ROOT,env=runtime_env({"is_share":"True","GSV_LESSON_USER":user,"GSV_LESSON_PASS":password}))
