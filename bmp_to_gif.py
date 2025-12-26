#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BMP画像をGIFアニメーションに変換するスクリプト
"""

import os
import re
from pathlib import Path
from PIL import Image

def natural_sort_key(s):
    """自然順ソート用のキー関数"""
    return [int(c) if c.isdigit() else c.lower() for c in re.split('([0-9]+)', str(s))]

def convert_bmp_to_gif(
    input_folder,
    output_file="output.gif",
    duration=100,
    loop=0,
    resize_width=None,
    resize_height=None,
    colors=256,
    optimize=True,
    quality=75
):
    """
    BMPファイルをGIFアニメーションに変換
    
    Parameters:
    -----------
    input_folder : str
        BMPファイルが格納されているフォルダパス
    output_file : str
        出力するGIFファイル名（デフォルト: output.gif）
    duration : int
        各フレームの表示時間（ミリ秒、デフォルト: 100）
    loop : int
        ループ回数（0=無限ループ、デフォルト: 0）
    resize_width : int or None
        リサイズ後の幅（Noneの場合は元のサイズ）
    resize_height : int or None
        リサイズ後の高さ（Noneの場合は元のサイズ）
    colors : int
        使用する色数（1-256、少ないほどファイルサイズ削減、デフォルト: 256）
    optimize : bool
        最適化を有効にする（デフォルト: True）
    quality : int
        品質設定（1-100、低いほどファイルサイズ削減、デフォルト: 75）
    """
    
    # フォルダの存在確認
    input_path = Path(input_folder)
    if not input_path.exists():
        raise FileNotFoundError(f"フォルダが見つかりません: {input_folder}")
    
    # BMPファイルを取得して自然順ソート
    bmp_files = sorted(
        [f for f in input_path.glob("*.bmp")],
        key=natural_sort_key
    )
    
    if not bmp_files:
        raise FileNotFoundError(f"BMPファイルが見つかりません: {input_folder}")
    
    print(f"検出されたBMPファイル数: {len(bmp_files)}")
    
    # 画像を読み込み
    frames = []
    for i, bmp_file in enumerate(bmp_files):
        print(f"処理中 ({i+1}/{len(bmp_files)}): {bmp_file.name}")
        
        img = Image.open(bmp_file)
        
        # RGBAまたはRGBに変換
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')
        
        # リサイズ処理
        if resize_width or resize_height:
            original_width, original_height = img.size
            
            if resize_width and resize_height:
                new_size = (resize_width, resize_height)
            elif resize_width:
                ratio = resize_width / original_width
                new_size = (resize_width, int(original_height * ratio))
            else:
                ratio = resize_height / original_height
                new_size = (int(original_width * ratio), resize_height)
            
            # 高品質なリサイズ（Lanczos補間）
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # 色数を削減（パレットモードに変換）
        if colors < 256:
            img = img.convert('P', palette=Image.ADAPTIVE, colors=colors)
        
        frames.append(img)
    
    # GIFとして保存
    print(f"\nGIFを生成中...")
    frames[0].save(
        output_file,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=loop,
        optimize=optimize,
        quality=quality
    )
    
    # ファイルサイズを表示
    file_size = os.path.getsize(output_file)
    file_size_mb = file_size / (1024 * 1024)
    
    print(f"\n完了！")
    print(f"出力ファイル: {output_file}")
    print(f"ファイルサイズ: {file_size_mb:.2f} MB ({file_size:,} bytes)")
    print(f"フレーム数: {len(frames)}")
    print(f"フレームレート: {1000/duration:.1f} fps")


if __name__ == "__main__":
    # ==================== 設定項目 ====================
    
    # 入力フォルダ（BMPファイルがあるフォルダ）
    INPUT_FOLDER = "./images"  # ここを変更してください
    
    # 出力ファイル名
    OUTPUT_FILE = "animation.gif"
    
    # フレーム間隔（ミリ秒）- 小さいほど速い
    DURATION = 100  # 100ms = 10fps
    
    # ループ回数（0 = 無限ループ）
    LOOP = 0
    
    # リサイズ設定（Noneで元のサイズのまま）
    RESIZE_WIDTH = 800  # 幅を800pxに（Noneで無効）
    RESIZE_HEIGHT = None  # 高さは自動計算（Noneで無効）
    
    # 色数（1-256）- 少ないほどファイルサイズ削減、画質低下
    # 推奨: 256(最高), 128(高), 64(中), 32(低)
    COLORS = 128
    
    # 最適化（True推奨）
    OPTIMIZE = True
    
    # 品質（1-100）- 低いほどファイルサイズ削減、画質低下
    QUALITY = 75
    
    # ==================================================
    
    try:
        convert_bmp_to_gif(
            input_folder=INPUT_FOLDER,
            output_file=OUTPUT_FILE,
            duration=DURATION,
            loop=LOOP,
            resize_width=RESIZE_WIDTH,
            resize_height=RESIZE_HEIGHT,
            colors=COLORS,
            optimize=OPTIMIZE,
            quality=QUALITY
        )
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

