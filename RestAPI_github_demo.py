from flask import Flask, request, jsonify       #jsonify python dicti json döndürür
import requests                                 #http istekleri için 
import random
import threading
import time

app = Flask(__name__)


# GET ISSUE FROM GITHUB
@app.route('/get_issue', methods=['GET'])       #get endpointi
def get_issue():

    url = "https://api.github.com/repos/{username}/{repo_name}/issues"

    try:
        response = requests.get(
            url,
            headers={"Accept": "application/vnd.github+json"}
        )

        print("GitHub Status:", response.status_code)

        data = response.json()

        # API hata kontrolü
        if isinstance(data, dict) and "message" in data:
            return jsonify({
                "error": "GitHub API error",
                "github_message": data["message"]
            }), 500

        if not isinstance(data, list) or len(data) == 0:
            return jsonify({"error": "No issues found"}), 404

        issue = random.choice(data)

        issue_data = {
            "issue_id": issue["id"],
            "issue_key": issue["number"],
            "issue_txt": issue["title"],
            "user": issue["user"]["login"]
        }

        return jsonify(issue_data)

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# ML CLASSIFIER
def ml_classify(txt):

    txt = txt.lower()

    if "error" in txt or "fail" in txt or "bug" in txt:
        return "BUG"
    elif "question" in txt:
        return "QUESTION"
    else:
        return "TASK"


# UPDATE ISSUE SIMULATION

@app.route('/update_issue', methods=["POST"])       #post endpointi
def update_issue():

    data = request.json

    issue_key = data.get("issue_key")
    classification = data.get("classification")

    print(
        f"\nSimulated POST:  Issue {issue_key} classified as {classification}"
    )

    return jsonify({
        "status": "ok",
        "situation" : "successfull",
        "issue_key": issue_key,
        "classification": classification
    })


def post_github_comment(issue_number, classification):
    token = "fine_grained_token"
    post_url = f"https://api.github.com/repos/{username}/{repo_name}/issues/{issue_number}/comments"

    headers = {
        "Authorization" : f"Bearer {token}",
        "Accept" : "application/vnd.github+json"
    }

    comment_body = {
        "body": f"""
        This issue was automatically analyzed. 
        An automated comment was written.

        Classification: {classification}
        """
    }

    response = requests.post(post_url, json=comment_body, headers=headers)
    print("GitHub comment status:", response.status_code)
    print(response.text)


def test_flow():

    time.sleep(3)       #flask server açılır 3 sn
    print("\nTest Flow Started")

    get_url = "https://api.github.com/repos/{username}/{repo_name}/issues"

    try:
        # GitHub Issues çek
        response = requests.get(get_url, headers={"Accept": "application/vnd.github+json"})
        if response.status_code != 200:
            print("GitHub GET FAILED:", response.status_code, response.text)
            return

        issues = response.json()
        if not issues:
            print("No issues found on GitHub.")
            return

        issue = random.choice(issues)
        print("\nSelected Issue:")
        print(f"ID: {issue['id']}, Number: {issue['number']}, Title: {issue['title']}")

        #  ML sınıflandırması
        classification = ml_classify(issue["title"])
        print("ML Classification Result:", classification)

        # GitHub comment gönder
        post_github_comment(issue["number"], classification)
        print("\nFlow Completed\n")

    except Exception as e:
        print("ERROR in flow test:", e)




if __name__ == '__main__':

    print("Starting GitHub Demo Server on port 5000...")

    server_thread = threading.Thread(
        target=lambda: app.run(
            port=5000,
            debug=True,           # hata görünür
            use_reloader=False
        )
    )
    server_thread.start()
    test_flow()