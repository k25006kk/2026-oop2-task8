from datetime import datetime
from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

# 接待モード用: プレイヤーの手に対して「負ける手」
LOSING_HAND = {"rock": "scissor", "scissor": "paper", "paper": "rock"}

# 占い用: 「余り」をインデックスにして取り出す結果テーブル
URANAI_TABLE = [5, 1, 3, 2, 4]

# 占い結果(1〜5)ごとの運勢ラベルとメッセージ
URANAI_RESULTS = {
    5: ("大吉", "最高の一日になります！何事もうまくいくでしょう。"),
    4: ("中吉", "良いことがありそうです。積極的に行動しましょう。"),
    3: ("小吉", "平穏な一日です。いつも通りのペースを大切に。"),
    2: ("末吉", "少し注意が必要な日です。忘れ物に気をつけましょう。"),
    1: ("凶", "今日は無理をせず、ゆっくり休むのが吉です。"),
}
URANAI_ERROR_MESSAGE = "入力不備で占えませんでした"


def to_yyyymmdd(d):
    """datetime を yyyyMMdd 形式の整数にする(年が4桁未満でも崩れないように自前で組み立てる)"""
    return d.year * 10000 + d.month * 100 + d.day


def calc_uranai(name, birthday_str, now=None):
    """名前と生年月日(yyyy-MM-dd)から占い結果(1〜5)を返す。入力不備のときは None を返す。"""
    if not name or not birthday_str:
        return None
    try:
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        # 日付として解釈できない形式・存在しない日付
        return None

    today_int = to_yyyymmdd(now or datetime.now())
    birth_int = to_yyyymmdd(birth_date)

    diff = abs(today_int - birth_int)
    index = (diff * len(name)) % 5
    return URANAI_TABLE[index]

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # <input type="checkbox" id="is_settai" name="is_settai" value="on">
    # チェックが入っているときだけ "on" が送られ、外れているときはデータ自体が来ない(None)
    is_settai = bool(request.form.get("is_settai"))

    if is_settai:
        # 接待モード: 後出し(未選択)でもグーを出したことにして、CPUは必ず負ける
        if hand is None:
            hand = "rock"
        cpu = LOSING_HAND[hand]
    else:
        # リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # プレイヤーが勝ったかどうか(勝ったときだけ結果メッセージを赤くする)
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    # 前後の空白を除去して、空白だけの入力も「未入力」として扱う
    name = request.form.get("name", "").strip()
    birthday = request.form.get("birthday", "").strip()

    rank = calc_uranai(name, birthday)

    if rank is None:
        # 入力不備: 結果は1、メッセージは固定
        is_error = True
        rank = 1
        label = "入力不備"
        message = URANAI_ERROR_MESSAGE
    else:
        is_error = False
        label, message = URANAI_RESULTS[rank]

    return render_template('uranai_play.html',
                           name=name,
                           rank=rank,
                           label=label,
                           message=message,
                           is_error=is_error)


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)
