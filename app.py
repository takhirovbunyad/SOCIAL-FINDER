from flask import Flask, render_template_string, request, jsonify
import requests

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Social Finder</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, sans-serif;
            background: linear-gradient(135deg, #0f0f0f, #1c1c1c);
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            color: #fff;
        }
        .container {
            background: rgba(20, 20, 20, 0.7);
            backdrop-filter: blur(35px);
            width: 90%;
            max-width: 500px;
            padding: 50px;
            border-radius: 50px;
            box-shadow: 0 80px 250px rgba(0,0,0,0.7);
            text-align: center;
        }
        h2 {
            margin-bottom: 30px;
            font-size: 35px;
            background: linear-gradient(90deg, #00ffcc, #0072ff); 
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        input {
            width: 95%;
            padding: 15px;
            margin: 20px 0;
            border-radius: 40px;
            border: none;
            font-size: 17px;
            outline: none;
            background: rgba(255,255,255,0.1);
            color: #fff;
        }
        input::placeholder {
            color: #aaa;
        }
        .buttons {
            display: flex;
            gap: 20px;
            margin-top: 10px;
        }
        button {
            flex: 1;
            background: linear-gradient(90deg, #00ffcc, #0072ff);
            color: #000;
            font-weight: bold;
            border: none;
            padding: 12px 20px;
            border-radius: 15px;
            font-size: 18px;
            cursor: pointer;
            transition: 0.5s;
        }
        button:hover:enabled {
            filter: brightness(1.2);
        }
        button:disabled {
            filter: blur(1px) brightness(0.7);
            cursor: not-allowed;
        }
        .stats {
            margin-top: 15px;
            font-size: 14px;
            background: rgba(255,255,255,0.1);
            padding: 8px;
            border-radius: 8px;
        }
        .result {
            margin-top: 20px;
            text-align: left;
        }
        .result h3 {
            color: #00ffcc;
            margin-bottom: 10px;
            font-size: 18px;
        }
        .result a {
            display: block;
            background: rgba(255,255,255,0.05);
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            color: #00ffcc;
            text-decoration: none;
            font-size: 15px;
            transition: background 0.3s;
        }
        .result a:hover {
            background: rgba(0,255,204,0.2);
        }
        .loading {
            margin-top: 20px;
            font-size: 16px;
            color: #ccc;
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>🔍 BITBOT</h2>
        <input type="text" id="username" placeholder="Username yoki ID kiriting">
        <div class="buttons">
            <button id="searchBtn" onclick="findProfiles()">Qidirish</button>
            <button id="similarBtn" onclick="findSimilar()" disabled>O'xshash profillar</button>
        </div>
        <div id="loading" class="loading"></div>
        <div class="stats" id="stats"></div>
        <div id="results" class="result"></div>
        <div id="similar" class="result"></div>
    </div>

    <script>
        function findProfiles(){
            let user = document.getElementById("username").value.trim();
            let resultsDiv = document.getElementById("results");
            let loadingDiv = document.getElementById("loading");
            let statsDiv = document.getElementById("stats");
            let similarDiv = document.getElementById("similar");
            let similarBtn = document.getElementById("similarBtn");

            resultsDiv.innerHTML = "";
            similarDiv.innerHTML = "";
            statsDiv.innerHTML = "";

            if(!user){
                resultsDiv.innerHTML = "<p style='color:red;'>Iltimos, username kiriting!</p>";
                return;
            }

            loadingDiv.innerHTML = "🔄 Qidirilmoqda...";
            similarBtn.disabled = true;

            fetch("/search?user=" + user)
            .then(res => res.json())
            .then(data => {
                loadingDiv.innerHTML = "";
                statsDiv.innerHTML = `Qidirilgan saytlar: <b>${data.total_sites}</b> | Topilgan: <b>${data.found_sites}</b>`;
                resultsDiv.innerHTML = "<h3>Topilgan profillar:</h3>";
                if(data.links.length === 0){
                    resultsDiv.innerHTML += "<p style='color:red;'>Hech narsa topilmadi.</p>";
                } else {
                    data.links.forEach(link => {
                        resultsDiv.innerHTML += `<a href="${link}" target="_blank">${link}</a>`;
                    });
                }
                // Tugmani aktiv qilish
                similarBtn.disabled = false;
            })
            .catch(() => {
                loadingDiv.innerHTML = "";
                resultsDiv.innerHTML = "<p style='color:red;'>Xatolik yuz berdi, qayta urinib ko'ring.</p>";
            });
        }

        function findSimilar(){
            let user = document.getElementById("username").value.trim();
            let loadingDiv = document.getElementById("loading");
            let similarDiv = document.getElementById("similar");

            if(!user) return;

            loadingDiv.innerHTML = "🔄 O'xshash profillar qidirilmoqda...";
            similarDiv.innerHTML = "";

            fetch("/similar_profiles?user=" + user)
            .then(res => res.json())
            .then(sim => {
                loadingDiv.innerHTML = "";
                similarDiv.innerHTML = "<h3>O'xshash profillar:</h3>";
                if(sim.length === 0){
                    similarDiv.innerHTML += "<p style='color:orange;'>O'xshash topilmadi.</p>";
                } else {
                    sim.forEach(link => {
                        similarDiv.innerHTML += `<a href="${link}" target="_blank">${link}</a>`;
                    });
                }
            });
        }
    </script>
</body>
</html>
"""

SOCIAL_PLATFORMS = {
    "Telegram": "https://t.me/{}",
    "Instagram": "https://instagram.com/{}",
    "YouTube": "https://youtube.com/@{}",
    "Facebook": "https://facebook.com/{}",
    "Twitter": "https://twitter.com/{}",
    "GitHub": "https://github.com/{}",
    "Reddit": "https://reddit.com/user/{}",
    "LinkedIn": "https://www.linkedin.com/in/{}",
    "Pinterest": "https://www.pinterest.com/{}",
    "PUBG Lookup": "https://pubglookup.com/player/pc/{}",
    "Spotify": "https://open.spotify.com/user/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "StackOverflow": "https://stackoverflow.com/users/{}",
    "Twitch": "https://www.twitch.tv/{}",
    "dev.to": "https://dev.to/{}"
}

def check_profile(url):
    try:
        r = requests.head(url, timeout=3)
        return r.status_code == 200
    except:
        return False

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/search")
def search():
    user = request.args.get("user")
    if not user:
        return jsonify({"total_sites": 0, "found_sites": 0, "links": []})

    total_sites = len(SOCIAL_PLATFORMS)
    found_links = []

    for _, template in SOCIAL_PLATFORMS.items():
        url = template.format(user)
        if check_profile(url):
            found_links.append(url)

    return jsonify({
        "total_sites": total_sites,
        "found_sites": len(found_links),
        "links": found_links
    })

@app.route("/similar_profiles")
def similar_profiles():
    user = request.args.get("user", "")
    if not user:
        return jsonify([])

    variants = [
        user, user + "1", user + "123",
        user + "_dev", user + "_pro",
        user + "_official" , user + "_org"
    ]

    found_links = []
    for variant in variants:
        for _, template in SOCIAL_PLATFORMS.items():
            url = template.format(variant)
            if check_profile(url):
                found_links.append(url)

    return jsonify(found_links)

if __name__ == "__main__":
    app.run(debug=True)
