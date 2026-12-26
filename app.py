import os
from datetime import date
from flask import Flask, abort, redirect, render_template_string, request, send_from_directory, session

# ===================== EDIT ONLY THIS PART =====================
HER_NAME   = "My Princess Sonita"
YOUR_NAME  = "Vannoy"
START_DATE = date(2025, 12, 27)      # the day you became a couple (year, month, day)
PASSWORD   = "27122025"              # secret code: your date as DDMMYYYY
HINT       = "The day we became us (date b confess) (DDMMYYYY)"

LETTER = """Happy 1st anniversary, my love.

One year ago my life became brighter, and you are the reason.
Thank you for your smile, your patience and your kindness.
Thank you for staying with me on good days and hard days.

I don't need a perfect life. I just want a life with you.

I love you, today and always."""

REASONS = [
    ("😊", "Your smile", "It fixes my worst day in one second."),
    ("🤗", "Your hugs", "They feel like home."),
    ("😂", "Your laugh", "It is my favorite sound."),
    ("💪", "Your strength", "You make me want to be better."),
    ("🍜", "Eating together", "Even simple food is special with you."),
    ("💖", "Just you", "I love you for being you."),
]
# Yes/No questions: (question, happy answer after she says Yes)
QUESTIONS = [
    ("Do you love me? 🥺", "I knew it! I love you more 💕"),
    ("Do you miss me when I'm not there? 🥹", "I miss you even more!"),
    ("Am I the most handsome boyfriend? 😎", "Correct answer. You have great taste 😂"),
    ("Can I have a hug when we meet? 🤗", "One hug? No, one hundred!"),
    ("Will you eat with me this weekend? 🍜", "Yay! You choose, I pay 😄"),
    ("Will you forgive me when I'm silly? 🙊", "Thank you, because I will be silly again"),
    ("Will you stay with me for many more years? 💍", "Best answer of my life 🥰"),
]

COUPONS = ["One big hug 🤗", "Dinner, my treat 🍲", "Movie night, you pick 🎬",
           "A photo shoot just for you 📸", "You win one argument 😆", "Bubble tea date 🧋"]
# ===============================================================

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24)
FOLDER = os.path.dirname(os.path.abspath(__file__))
PHOTOS = [f"photo{i}.jpg" for i in range(1, 7)]

STYLE = """
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>For You 💖</title>
<link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@700&family=Poppins:wght@300;600&family=Noto+Sans+Khmer:wght@400;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Poppins,'Noto Sans Khmer',sans-serif;color:#fff;text-align:center;min-height:100vh;overflow-x:hidden;
 background:linear-gradient(135deg,#2b0a3d,#8e1854,#ff5c8a);background-size:300% 300%;animation:bg 12s ease infinite}
@keyframes bg{50%{background-position:100% 100%}}
h1,h2{font-family:'Dancing Script','Noto Sans Khmer',cursive;text-shadow:0 0 18px #ff8fb1}
h1{font-size:2.8rem}h2{font-size:2.2rem;margin-bottom:20px}
section{max-width:720px;margin:auto;padding:60px 18px}
.glass{background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.25);border-radius:22px;padding:26px;backdrop-filter:blur(8px)}
button,input{font:inherit;border:0;border-radius:40px;padding:13px 28px;margin:8px}
button{background:#fff;color:#c2185b;font-weight:600;cursor:pointer;box-shadow:0 6px 20px #0004}
input{text-align:center;width:220px}
.fly{position:fixed;pointer-events:none;z-index:9;animation:up linear forwards}
@keyframes up{from{transform:translateY(0) rotate(0)}to{transform:translateY(-115vh) rotate(360deg);opacity:0}}
.big{font-size:6rem;cursor:pointer;display:inline-block;animation:beat 1.1s infinite}
@keyframes beat{15%{transform:scale(1.2)}30%{transform:scale(1)}}
</style>
<script>
function heart(x, y, size){
  const h = document.createElement('div');
  const list = ['💖','💕','💗','🌹','✨'];
  h.className = 'fly';
  h.textContent = list[Math.floor(Math.random()*list.length)];
  h.style.left = x + 'px';
  h.style.top = y + 'px';
  h.style.fontSize = size + 'px';
  h.style.animationDuration = (4 + Math.random()*4) + 's';
  document.body.appendChild(h);
  setTimeout(() => h.remove(), 8000);
}
setInterval(() => heart(Math.random()*(innerWidth-30), innerHeight, 14+Math.random()*22), 400);
addEventListener('click', e => { for(let i=0;i<5;i++) heart(e.clientX + Math.random()*60-30, e.clientY, 20); });
</script>
"""

LOCK = """<!doctype html><html><head>""" + STYLE + """</head><body>
<section style="padding-top:18vh"><div class="glass">
  <div class="big">🔐</div>
  <h1>Only for {{ her }}</h1>
  <p>{{ hint }}</p>
  <form method="post">
    <input name="code" type="password" inputmode="numeric" placeholder="Secret code" required>
    <button>Open 💌</button>
  </form>
  {% if wrong %}<p>Oops, try again my love 🥺</p>{% endif %}
</div></section></body></html>"""

HOME = """<!doctype html><html><head>""" + STYLE + """
<style>
#intro{position:fixed;inset:0;z-index:5;display:flex;flex-direction:column;justify-content:center;align-items:center;background:#2b0a3d}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:18px}
.card{height:170px;perspective:800px;cursor:pointer}
.inner{position:relative;width:100%;height:100%;transition:transform .7s;transform-style:preserve-3d}
.card.flip .inner{transform:rotateY(180deg)}
.face{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:14px;border-radius:18px;backface-visibility:hidden;-webkit-backface-visibility:hidden;background:#ffffff26}
.back{transform:rotateY(180deg);background:#fff;color:#c2185b}
.polaroid{background:#fff;padding:10px 10px 38px;border-radius:6px;transform:rotate(-4deg);transition:.3s}
.polaroid:nth-child(even){transform:rotate(4deg)}
.polaroid:hover{transform:scale(1.08)}
.polaroid img{width:100%;aspect-ratio:1;object-fit:cover;display:block}
.time{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}
.time div{min-width:80px}.time b{display:block;font-size:2rem}
#arena{position:relative;height:280px;margin-top:14px;border:2px dashed #fff6;border-radius:18px;overflow:hidden}
#target{position:absolute;left:40%;top:40%;font-size:2rem;margin:0;padding:8px 16px;transition:left .25s,top .25s}
.coupon{background:#fff;color:#c2185b;font-weight:600;border:3px dashed #ff5c8a;border-radius:16px;min-height:100px;display:flex;align-items:center;justify-content:center;font-size:2rem;cursor:pointer;padding:10px}
.coupon.open{font-size:1.1rem}
#no,#yes{transition:transform .2s}
#letter{white-space:pre-line;line-height:1.9;text-align:left;min-height:200px}
</style></head><body>

<div id="intro">
  <div class="big" onclick="openGift()">💝</div>
  <h1>Hi {{ her }}</h1>
  <p>Tap the gift to open it</p>
</div>

<section>
  <h1>Happy 1st Anniversary 🎉</h1>
  <p>{{ you }} 💞 {{ her }}</p>
</section>

<section><h2>We have been in love for</h2>
  <div class="time glass">
    <div><b id="d">0</b>days</div><div><b id="h">0</b>hours</div>
    <div><b id="m">0</b>minutes</div><div><b id="s">0</b>seconds</div>
  </div>
</section>

<section><h2>A letter for you 💌</h2><div class="glass" id="letter"></div></section>

{% if photos %}
<section><h2>Our memories 📸</h2><div class="grid">
  {% for p in photos %}<div class="polaroid"><img src="/photo/{{ p }}" alt="us"></div>{% endfor %}
</div></section>
{% endif %}

<section><h2>Why I love you (tap the cards)</h2><div class="grid">
  {% for icon, title, text in reasons %}
  <div class="card" onclick="this.classList.toggle('flip')"><div class="inner">
    <div class="face"><span style="font-size:2.6rem">{{ icon }}</span>{{ title }}</div>
    <div class="face back">{{ text }}</div>
  </div></div>
  {% endfor %}
</div></section>

<section><h2>Catch my love 🎯</h2><div class="glass">
  <p>Catch 10 hearts to unlock your love coupons. Score: <b id="score">0</b>/10</p>
  <div id="arena"><button id="target">💗</button></div>
</div></section>

<section id="gifts" hidden><h2>Your love coupons 🎟️</h2>
  <p>Tap to open, then screenshot to use one</p><br>
  <div class="grid">
  {% for c in coupons %}<div class="coupon" data-gift="{{ c }}">🎁</div>{% endfor %}
  </div></section>

<section style="min-height:80vh"><h2>The love test 💘</h2><div class="glass">
  <p id="step"></p>
  <div class="big" id="face">🥺</div>
  <h2 id="q"></h2>
  <div id="btns"><button id="yes">Yes 💖</button><button id="no">No 🙈</button></div>
  <button id="next" hidden></button>
</div></section>

{% if music %}<audio id="song" src="/song" loop></audio>{% endif %}

<script>
const letter = {{ letter|tojson }};
let started = false;
function openGift(){
  if(started) return;
  started = true;
  document.getElementById('intro').style.display = 'none';
  const song = document.getElementById('song');
  if(song) song.play().catch(()=>{});
}

// typing effect starts when she scrolls to the letter
const box = document.getElementById('letter');
const watcher = new IntersectionObserver(list => {
  if(!list[0].isIntersecting) return;
  watcher.disconnect();
  const chars = Array.from(letter);
  let i = 0;
  const t = setInterval(() => { box.textContent += chars[i++]; if(i >= chars.length) clearInterval(t); }, 45);
}, {threshold: 0.3});
watcher.observe(box);

// love counter
const start = new Date('{{ start }}T00:00:00+07:00');
function tick(){
  let s = Math.max(0, Math.floor((Date.now() - start) / 1000));
  d.textContent = Math.floor(s/86400);
  h.textContent = Math.floor(s%86400/3600);
  m.textContent = Math.floor(s%3600/60);
  document.getElementById('s').textContent = s%60;
}
tick(); setInterval(tick, 1000);

function party(n){
  for(let i=0;i<n;i++) setTimeout(() => heart(Math.random()*innerWidth, innerHeight, 20+Math.random()*30), i*25);
}

// catch the heart game
const target = document.getElementById('target'), arena = document.getElementById('arena');
let score = 0;
function jump(){
  if(score >= 10) return;
  target.style.left = Math.random()*(arena.clientWidth - 75) + 'px';
  target.style.top = Math.random()*(arena.clientHeight - 65) + 'px';
}
let mover = setInterval(jump, 1100);
target.onclick = () => {
  if(score >= 10) return;
  document.getElementById('score').textContent = ++score;
  jump();
  if(score === 10){
    clearInterval(mover);
    target.textContent = '🏆';
    document.getElementById('gifts').hidden = false;
    party(80);
    setTimeout(() => document.getElementById('gifts').scrollIntoView({behavior:'smooth'}), 700);
  }
};
document.querySelectorAll('.coupon').forEach(c => c.onclick = () => {
  c.textContent = c.dataset.gift;
  c.classList.add('open');
});

// yes / no love test
const questions = {{ questions|tojson }};
const teases = ['Are you sure? 🥺','Think again 😢','Wrong button 😝','Nope, try Yes 💕','My heart! 💔','You cannot catch me 🏃'];
const faces = ['🥺','😢','😭','🙈','💔','😵'];
const $ = id => document.getElementById(id);
const yes = $('yes'), no = $('no'), next = $('next');
let at = 0, tries = 0;

function show(){
  tries = 0;
  $('step').textContent = 'Question ' + (at+1) + ' of ' + questions.length;
  $('q').textContent = questions[at][0];
  $('face').textContent = '🥺';
  $('btns').hidden = false;
  next.hidden = true;
  no.textContent = 'No 🙈';
  no.style.transform = yes.style.transform = '';
}

// "No" uses a different trick on each question
function dodge(e){
  e.preventDefault(); e.stopPropagation();
  tries++;
  no.textContent = teases[(tries-1) % teases.length];
  $('face').textContent = faces[(tries-1) % faces.length];
  yes.style.transform = 'scale(' + Math.min(1 + tries*0.12, 1.7) + ')';
  const x = Math.random()*160 - 80, y = Math.random()*120 - 40;
  const trick = at % 4;
  if(trick === 0) no.style.transform = `translate(${x}px,${y}px)`;
  if(trick === 1) no.style.transform = 'scale(' + Math.max(1 - tries*0.15, 0.25) + ')';
  if(trick === 2) no.style.transform = `translate(${x}px,0) rotate(${tries*180}deg)`;
  if(trick === 3 && tries > 3) no.textContent = 'Yes 💖 (I changed my mind)';
}
no.addEventListener('pointerdown', e => {
  if(at % 4 === 3 && tries > 3) return;   // it has turned into a Yes button
  dodge(e);
});
no.addEventListener('mouseenter', e => { if(at % 4 === 0) dodge(e); });
no.onclick = () => { if(at % 4 === 3 && tries > 3) accept(); };

function accept(){
  $('q').textContent = questions[at][1];
  $('face').textContent = '🥰';
  $('btns').hidden = true;
  next.hidden = false;
  next.textContent = at < questions.length-1 ? 'Next question ➡️' : 'See the result 💘';
  party(35);
}
yes.onclick = accept;

next.onclick = () => {
  at++;
  if(at < questions.length) return show();
  if(at === questions.length){
    $('step').textContent = 'Result';
    $('face').textContent = '💞';
    $('q').textContent = 'Love score: 1000%! You are stuck with me forever 😘';
    next.textContent = 'Play again 🔁';
    party(200);
    return;
  }
  at = 0; show();
};
show();
</script>
</body></html>"""

def exists(name):
    return os.path.isfile(os.path.join(FOLDER, name))

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        if request.form.get("code", "").strip() == PASSWORD:
            session["ok"] = True
            return redirect("/")
        return render_template_string(LOCK, her=HER_NAME, hint=HINT, wrong=True)
    if not session.get("ok"):
        return render_template_string(LOCK, her=HER_NAME, hint=HINT, wrong=False)
    return render_template_string(
        HOME, her=HER_NAME, you=YOUR_NAME, start=START_DATE.isoformat(), letter=LETTER,
        reasons=REASONS, questions=QUESTIONS, coupons=COUPONS, photos=[p for p in PHOTOS if exists(p)], music=exists("song.mp3"))

@app.route("/photo/<name>")
def photo(name):
    if not session.get("ok") or name not in PHOTOS:
        abort(404)
    return send_from_directory(FOLDER, name)

@app.route("/song")
def song():
    if not session.get("ok"):
        abort(404)
    return send_from_directory(FOLDER, "song.mp3")

if __name__ == "__main__":
    app.run(debug=True)