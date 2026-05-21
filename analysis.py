import pandas as pd
import matplotlib.pyplot as plt
import os
import re

# =========================
# 日本語フォント設定
# =========================
plt.rcParams["font.family"] = "Meiryo"
plt.rcParams["axes.unicode_minus"] = False

# =========================
# Excelファイル読み込み
# =========================
base_dir = os.path.dirname(__file__)
excel_path = os.path.join(base_dir, "Book1.xlsx")
df = pd.read_excel(excel_path)

# =========================
# 再生回数を数値化
# =========================
df["再生回数"] = (
    df["再生回数"]
    .astype(str)
    .str.replace(",", "", regex=False)
    .str.extract(r"(\d+)")[0]
    .astype(float)
)

# =========================
# 動画時間を分に変換
# =========================
def convert_duration_to_minutes(value):
    if pd.isna(value):
        return None

    if hasattr(value, "hour") and hasattr(value, "minute"):
        return value.hour * 60 + value.minute + value.second / 60

    text = str(value)

    if "1900-01-01" in text:
        time_part = text.split(" ")[-1]
        parts = time_part.split(":")
        return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60

    if ":" in text:
        parts = text.split(":")
        try:
            if len(parts) == 2:
                return int(parts[0]) + int(parts[1]) / 60
            elif len(parts) == 3:
                return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60
        except ValueError:
            return None

    minutes = re.search(r"(\d+)分", text)
    seconds = re.search(r"(\d+)秒", text)

    m = int(minutes.group(1)) if minutes else 0
    s = int(seconds.group(1)) if seconds else 0

    if m == 0 and s == 0:
        return None

    return m + s / 60


df["動画時間_分"] = df["動画時間"].apply(convert_duration_to_minutes)

# =========================
# 投稿日を日付型に変換
# =========================
df["投稿日"] = pd.to_datetime(df["投稿日"], errors="coerce")

# =========================
# 分析用テキスト作成
# 空欄セルがあってもエラーにならないように fillna("") を使う
# =========================
df["分析用テキスト"] = (
    df["動画タイトル"].fillna("").astype(str)
    + " "
    + df["主な内容"].fillna("").astype(str)
    + " "
    + df["特徴"].fillna("").astype(str)
)

# =========================
# 1. キーワード分析
# =========================
keyword_rules = {
    "絶景・景色": ["絶景", "景色", "オーシャンビュー", "眺め"],
    "グルメ": ["グルメ", "食べ歩き", "しらす", "ランチ", "海鮮"],
    "デート": ["デート"],
    "夕日": ["夕日", "夕焼け"],
    "海": ["海", "海岸"],
    "その他": []
}

keyword_results = []

for keyword, words in keyword_rules.items():
    if keyword == "その他":
        continue

    mask = df["分析用テキスト"].apply(
        lambda text: any(word in str(text) for word in words)
    )

    count = mask.sum()
    total_views = df.loc[mask, "再生回数"].sum()
    average_views = df.loc[mask, "再生回数"].mean()

    keyword_results.append({
        "キーワード": keyword,
        "該当動画本数": count,
        "合計再生回数": total_views,
        "平均再生回数": average_views
    })

# その他の判定
matched_mask = pd.Series(False, index=df.index)

for keyword, words in keyword_rules.items():
    if keyword == "その他":
        continue

    temp_mask = df["分析用テキスト"].apply(
        lambda text: any(word in str(text) for word in words)
    )
    matched_mask = matched_mask | temp_mask

other_mask = ~matched_mask

keyword_results.append({
    "キーワード": "その他",
    "該当動画本数": other_mask.sum(),
    "合計再生回数": df.loc[other_mask, "再生回数"].sum(),
    "平均再生回数": df.loc[other_mask, "再生回数"].mean()
})

keyword_df = pd.DataFrame(keyword_results).fillna(0)

# キーワード出現本数グラフ
freq_df = keyword_df.sort_values("該当動画本数")

plt.figure(figsize=(10, 6))
plt.barh(freq_df["キーワード"], freq_df["該当動画本数"])
plt.xlabel("該当動画本数")
plt.title("江の島関連動画 キーワード別出現本数")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, "keyword_frequency.png"), dpi=300)
plt.show()

# キーワード別平均再生回数グラフ
views_df = keyword_df.sort_values("平均再生回数")

plt.figure(figsize=(10, 6))
plt.barh(views_df["キーワード"], views_df["平均再生回数"])

for i, value in enumerate(views_df["平均再生回数"]):
    plt.text(value, i, f"{value:,.0f}", va="center")

plt.xlabel("平均再生回数")
plt.title("江の島関連動画 キーワード別平均再生回数")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, "keyword_average_views.png"), dpi=300)
plt.show()

# =========================
# 2. 動画時間と再生回数の関係
# =========================
duration_df = df.dropna(subset=["動画時間_分", "再生回数"])

plt.figure(figsize=(10, 6))
plt.scatter(duration_df["動画時間_分"], duration_df["再生回数"])
plt.xlabel("動画時間（分）")
plt.ylabel("再生回数")
plt.title("動画時間と再生回数の関係")
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, "duration_vs_views.png"), dpi=300)
plt.show()

# =========================
# 3. 投稿日と再生回数の関係
# =========================
date_df = df.dropna(subset=["投稿日", "再生回数"])

plt.figure(figsize=(10, 6))
plt.scatter(date_df["投稿日"], date_df["再生回数"])
plt.xlabel("投稿日")
plt.ylabel("再生回数")
plt.title("投稿日と再生回数の関係")
plt.xticks(rotation=45)
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, "date_vs_views.png"), dpi=300)
plt.show()

# =========================
# 4. 上位5動画の共通点
# =========================
top5 = df.sort_values("再生回数", ascending=False).head(5)

top5_keyword_results = []

for keyword, words in keyword_rules.items():
    if keyword == "その他":
        continue

    mask = top5["分析用テキスト"].apply(
        lambda text: any(word in str(text) for word in words)
    )

    top5_keyword_results.append({
        "キーワード": keyword,
        "上位5動画での該当本数": mask.sum()
    })

top5_keyword_df = pd.DataFrame(top5_keyword_results).sort_values("上位5動画での該当本数")

plt.figure(figsize=(10, 6))
plt.barh(top5_keyword_df["キーワード"], top5_keyword_df["上位5動画での該当本数"])
plt.xlabel("該当本数")
plt.title("上位5動画に含まれるキーワード")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, "top5_keyword_frequency.png"), dpi=300)
plt.show()

# =========================
# 5. ターゲット分析
# =========================
def estimate_target(text):
    text = str(text)

    if "デート" in text or "夕日" in text or "夕焼け" in text:
        return "20〜30代カップル"
    elif "グルメ" in text or "食べ歩き" in text or "しらす" in text or "海鮮" in text:
        return "食べ歩き目的の観光客"
    elif "絶景" in text or "景色" in text or "海" in text:
        return "写真・映像映えを重視する観光客"
    elif "旅行" in text or "Vlog" in text or "日帰り" in text:
        return "日帰り旅行者"
    else:
        return "一般観光客"


df["想定ターゲット"] = df["分析用テキスト"].apply(estimate_target)

target_count = df["想定ターゲット"].value_counts().sort_values()

plt.figure(figsize=(10, 6))
plt.barh(target_count.index, target_count.values)
plt.xlabel("動画本数")
plt.title("江の島関連動画 想定ターゲット分類")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(base_dir, "target_analysis.png"), dpi=300)
plt.show()

# =========================
# 結果をExcel保存
# =========================
result_path = os.path.join(base_dir, "analysis_result.xlsx")

with pd.ExcelWriter(result_path) as writer:
    df.to_excel(writer, sheet_name="元データ_分析付き", index=False)
    keyword_df.to_excel(writer, sheet_name="キーワード分析", index=False)
    top5.to_excel(writer, sheet_name="上位5動画", index=False)
    top5_keyword_df.to_excel(writer, sheet_name="上位5共通点", index=False)
    target_count.to_excel(writer, sheet_name="ターゲット分析")

print("\n分析完了")
print("keyword_frequency.png を作成しました")
print("keyword_average_views.png を作成しました")
print("duration_vs_views.png を作成しました")
print("date_vs_views.png を作成しました")
print("top5_keyword_frequency.png を作成しました")
print("target_analysis.png を作成しました")
print("analysis_result.xlsx を作成しました")