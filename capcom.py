# ==================================================================
# capcom.py — APOLLO CAPCOM (Capsule Communicator)
# APOLLOの分析結果をClaude Code向けにファイル出力する通信モジュール
# ==================================================================

import os
import json
import shutil
import datetime
import streamlit as st


# ==================================================================
# --- セッション管理 ---
# ==================================================================

def get_output_base_dir():
    """outputディレクトリのベースパスを取得（絶対パス・相対パス両対応）"""
    custom_dir = st.session_state.get('capcom_output_dir', '').strip()
    if custom_dir:
        if os.path.isabs(custom_dir):
            return custom_dir
        else:
            # 相対パスはプロジェクトルート（capcom.pyの配置ディレクトリ）からの相対として解釈
            project_root = os.path.dirname(os.path.abspath(__file__))
            return os.path.abspath(os.path.join(project_root, custom_dir))
    # デフォルト: プロジェクトフォルダ内のoutput/
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def init_session():
    """
    CAPCOMセッションを作成し、ディレクトリ構造を生成する。
    session_stateへの書き込みをI/O操作より前に行い、
    Dropbox等の遅いストレージでもセッション状態が確実に設定されるようにする。

    Returns:
        tuple: (session_id, session_path)
    """
    now = datetime.datetime.now()
    session_id = now.strftime("session_%Y%m%d_%H%M%S")
    base_dir = get_output_base_dir()
    session_path = os.path.join(base_dir, session_id)

    # ★ session_stateへの書き込みを最初に行う（I/Oより前）
    st.session_state['capcom_session_id'] = session_id
    st.session_state['capcom_session_path'] = session_path
    st.session_state['_capcom_snap_count'] = 0
    st.session_state['_capcom_prompt_count'] = 0
    st.session_state['_capcom_data_count'] = 0

    # ディレクトリ作成（失敗してもsession_stateは設定済み）
    try:
        _ensure_dirs(session_path)
        # スキーマファイルをセッションフォルダにコピー
        _copy_schema_files(session_path)
        # 初期metadata.jsonを生成
        metadata = {
            "session_id": session_id,
            "created_at": now.isoformat(),
            "snapshots": []
        }
        _write_json(os.path.join(session_path, "metadata.json"), metadata)
        # patents.csv初期出力（基本カラムのみ、クラスタ列は後から追加）
        save_patents_csv()
    except OSError:
        pass  # ディレクトリ作成失敗は後続のsave時にリトライ

    return session_id, session_path


def is_active():
    """CAPCOMセッションがアクティブかどうかを判定（軽量版: session_stateのみで判定）"""
    return (
        'capcom_session_path' in st.session_state
        and st.session_state['capcom_session_path'] is not None
    )


def get_session_path():
    """現在のセッションパスを取得。非アクティブならNone"""
    if is_active():
        return st.session_state['capcom_session_path']
    return None


# ==================================================================
# --- スナップショット出力 ---
# ==================================================================

def save_snapshot_image(snap_id, image_bytes, index=None):
    """
    スナップショット画像をPNGで保存する。

    Args:
        snap_id: スナップショットID（ファイル名のベース）
        image_bytes: PNG画像のバイトデータ
        index: 連番（複数画像の場合）

    Returns:
        str: 保存したファイルの相対パス（session_pathからの相対）、または None
    """
    session_path = get_session_path()
    if session_path is None or image_bytes is None:
        return None

    _ensure_dirs(session_path)

    # ファイル名の安全化
    safe_id = _sanitize_filename(snap_id)
    if index is not None:
        filename = f"{safe_id}_{index}.png"
    else:
        filename = f"{safe_id}.png"

    filepath = os.path.join(session_path, "snapshots", filename)
    with open(filepath, 'wb') as f:
        f.write(image_bytes)

    return os.path.join("snapshots", filename)


def save_metadata(snapshots_list):
    """
    metadata.jsonを更新する。
    スナップショットリスト全体を上書き保存。

    Args:
        snapshots_list: スナップショットのメタデータリスト
    """
    session_path = get_session_path()
    if session_path is None:
        return

    meta_path = os.path.join(session_path, "metadata.json")

    # 既存のmetadataを読み込み
    metadata = _read_json(meta_path) or {}

    # スナップショット情報を構造化して保存
    serializable_snapshots = []
    for snap in snapshots_list:
        s = {}
        for k, v in snap.items():
            # 画像バイトデータやfigオブジェクトは除外
            if k in ('image', 'images', 'fig'):
                continue
            try:
                json.dumps(v)  # シリアライズ可能か確認
                s[k] = v
            except (TypeError, ValueError):
                s[k] = str(v)
        serializable_snapshots.append(s)

    metadata['snapshots'] = serializable_snapshots
    metadata['updated_at'] = datetime.datetime.now().isoformat()
    metadata['snapshot_count'] = len(serializable_snapshots)

    _write_json(meta_path, metadata)


# ==================================================================
# --- プロンプト出力 ---
# ==================================================================

def save_prompt(filename, prompt_text):
    """
    プロンプトをMarkdownファイルとして保存する。

    Args:
        filename: ファイル名（拡張子なし or .md付き）
        prompt_text: プロンプトのテキスト内容
    """
    session_path = get_session_path()
    if session_path is None or not prompt_text:
        return

    _ensure_dirs(session_path)

    if not filename.endswith('.md'):
        filename = filename + '.md'

    safe_name = _sanitize_filename(filename)
    filepath = os.path.join(session_path, "prompts", safe_name)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(prompt_text)

    _increment_counter('prompt')


# ==================================================================
# --- 生データ出力 ---
# ==================================================================

def save_data(filename, data):
    """
    分析結果を構造化JSONとして保存する。

    Args:
        filename: ファイル名（拡張子なし or .json付き）
        data: dict型のデータ
    """
    session_path = get_session_path()
    if session_path is None or data is None:
        return

    _ensure_dirs(session_path)

    if not filename.endswith('.json'):
        filename = filename + '.json'

    safe_name = _sanitize_filename(filename)
    filepath = os.path.join(session_path, "data", safe_name)

    _write_json(filepath, data)
    _increment_counter('data')


# ==================================================================
# --- VOYAGER分割出力 (v2) ---
# ==================================================================

def save_voyager_mission(mission_data):
    """voyager/mission.json を保存（問い + Evidence一覧）"""
    session_path = get_session_path()
    if session_path is None or mission_data is None:
        return
    _ensure_dirs(session_path)
    filepath = os.path.join(session_path, "voyager", "mission.json")
    _write_json(filepath, mission_data)


def save_voyager_evidence(filename, evidence_data):
    """voyager/evidence/{filename} を保存（個別Evidenceデータ）"""
    session_path = get_session_path()
    if session_path is None or evidence_data is None:
        return
    _ensure_dirs(session_path)
    safe_name = _sanitize_filename(filename)
    if not safe_name.endswith('.json'):
        safe_name += '.json'
    filepath = os.path.join(session_path, "voyager", "evidence", safe_name)
    _write_json(filepath, evidence_data)


def save_voyager_context(context_data):
    """voyager/context.json を保存（データセットメタ情報）"""
    session_path = get_session_path()
    if session_path is None or context_data is None:
        return
    _ensure_dirs(session_path)
    filepath = os.path.join(session_path, "voyager", "context.json")
    _write_json(filepath, context_data)


def list_data_files():
    """data/フォルダ内の全ファイル名リストを返す（CSV/JSON両方）"""
    session_path = get_session_path()
    if session_path is None:
        return []
    data_dir = os.path.join(session_path, "data")
    if not os.path.exists(data_dir):
        return []
    return sorted([f for f in os.listdir(data_dir)
                   if f.endswith('.json') or f.endswith('.csv')])


# ==================================================================
# --- patents.csv出力 ---
# ==================================================================

def save_patents_csv():
    """
    df_mainをCSVで出力する。
    init_session時に基本版を出力し、Saturn V/EAGLE実行後に随時更新される。
    クラスタ列は存在する場合のみ含まれる。
    """
    import pandas as pd

    session_path = get_session_path()
    if session_path is None:
        return

    df = st.session_state.get('df_main')
    if df is None or df.empty:
        return

    _ensure_dirs(session_path)

    col_map = st.session_state.get('col_map', {})

    # 基本カラム（col_mapのvalue=実カラム名を使用）
    base_keys = ['title', 'abstract', 'app_num', 'pub_number']
    derived_cols = ['applicant_main', 'inventor_main', 'year', 'ipc_main_group']
    # Saturn Vクラスタ列
    cluster_cols = ['cluster', 'cluster_label', 'umap_x', 'umap_y']

    export_cols = []

    # col_mapで定義された基本カラム
    for key in base_keys:
        actual_col = col_map.get(key)
        if actual_col and actual_col in df.columns:
            export_cols.append(actual_col)

    # 派生カラム（df_mainに直接存在する列名）
    for c in derived_cols:
        if c in df.columns:
            export_cols.append(c)

    # Saturn Vクラスタ列（あれば追加）
    for c in cluster_cols:
        if c in df.columns:
            export_cols.append(c)

    # 重複除去（順序維持）
    seen = set()
    unique_cols = []
    for c in export_cols:
        if c not in seen:
            seen.add(c)
            unique_cols.append(c)

    df_export = df[unique_cols].copy()

    # EAGLEクラスタ列（df_eagleがあれば結合）
    df_eagle = st.session_state.get('df_eagle')
    if df_eagle is not None and 'eagle_cluster' in df_eagle.columns:
        df_export['eagle_cluster'] = df_eagle['eagle_cluster'].values

    filepath = os.path.join(session_path, "data", "patents.csv")
    df_export.to_csv(filepath, index=False, encoding='utf-8-sig')


# ==================================================================
# --- テレメトリ ---
# ==================================================================

def increment_snap_count():
    """スナップショット操作カウンターを+1する（呼び出し側が制御）"""
    _increment_counter('snap')


def get_telemetry():
    """CAPCOMテレメトリ（session_stateベース、ファイルI/Oなし）"""
    return {
        'snapshots': st.session_state.get('_capcom_snap_count', 0),
        'prompts': st.session_state.get('_capcom_prompt_count', 0),
        'data': st.session_state.get('_capcom_data_count', 0),
    }


def _increment_counter(key):
    """内部テレメトリカウンター更新"""
    count_key = f'_capcom_{key}_count'
    st.session_state[count_key] = st.session_state.get(count_key, 0) + 1


# ==================================================================
# --- 内部ユーティリティ ---
# ==================================================================

def _ensure_dirs(session_path):
    """セッションディレクトリが確実に存在するようにする（遅延作成対応）"""
    try:
        os.makedirs(os.path.join(session_path, "snapshots"), exist_ok=True)
        os.makedirs(os.path.join(session_path, "prompts"), exist_ok=True)
        os.makedirs(os.path.join(session_path, "data"), exist_ok=True)
        os.makedirs(os.path.join(session_path, "voyager", "evidence"), exist_ok=True)
        os.makedirs(os.path.join(session_path, "reports"), exist_ok=True)
    except OSError:
        pass


def _copy_schema_files(session_path):
    """プロジェクトルートのcapcom_schemaをセッションフォルダにコピー"""
    project_root = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(project_root, "capcom_schema")
    dst = os.path.join(session_path, "capcom_schema")
    if not os.path.exists(src):
        return
    try:
        shutil.copytree(src, dst, dirs_exist_ok=True)
    except OSError as e:
        pass


def _sanitize_filename(name):
    """ファイル名に使えない文字を除去する"""
    # パスセパレータは保持（snapshots/xxx.png のため）
    # ファイル名部分のみ安全化
    base = os.path.basename(name)
    dir_part = os.path.dirname(name)

    # 危険な文字を除去
    safe = "".join(c for c in base if c.isalnum() or c in ('_', '-', '.'))
    if not safe:
        safe = "unnamed"

    if dir_part:
        return os.path.join(dir_part, safe)
    return safe


def _write_json(filepath, data):
    """JSON安全書き込み"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


def _read_json(filepath):
    """JSON安全読み込み"""
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None
