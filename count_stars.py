# Ultralytics 🚀 AGPL-3.0 License - https://ultralytics.com/license
"""
Count GitHub repository stars over a time period.

Usage:
    $ python count_stars.py --token YOUR_GITHUB_TOKEN --days 30
"""

import argparse
import time
from datetime import UTC, datetime

import pandas as pd
from github import Github  # pip install PyGithub
from tqdm import tqdm

# GitHub Personal Access Token
GITHUB_TOKEN = ""  # i.e. 'ghp_1gwB...'

# Repositories to track
REPOS = [
    # Ultralytics
    "ultralytics/ultralytics",
    "ultralytics/yolov5",
    "ultralytics/yolov3",
    # YOLO
    "meituan/yolov6",
    "WongKinYiu/yolov7",
    "Megvii-BaseDetection/YOLOX",
    "PaddlePaddle/Paddle",
    "open-mmlab/mmdetection",
    "deci-AI/super_gradients",
    # FAANG companies
    "facebookresearch/detectron2",
    "facebookresearch/segment-anything",
    "deepmind/deepmind-research",
    "aws/amazon-sagemaker-examples",
    "awslabs/autogluon",
    "microsoft/lightgbm",
    "microsoft/deepspeed",
    "openai/gpt-3",
    "apple/turicreate",
    "apple/coremltools",
    "google/automl",
    "google-research/google-research",
    "google-research/vision_transformer",
    "google-research/bert",
    "NVlabs/stylegan3",
    # Chinese companies
    "tencent/ncnn",
    # Startups/architectures
    "rwightman/pytorch-image-models",
    "streamlit/streamlit",
    "explosion/spaCy",
    "PyTorchLightning/pytorch-lightning",
    "ray-project/ray",
    "fastai/fastai",
    "alexeyab/darknet",
    "pjreddie/darknet",
    "wandb/client",
    "allegroai/clearml",
    "neuralmagic/sparseml",
    "MosaicML/composer",
    "nebuly-ai/nebullvm",
    "commaai/openpilot",
    "CorentinJ/Real-Time-Voice-Cloning",
    "iperov/DeepFaceLab",
    "ageitgey/face_recognition",
    "huggingface/transformers",
]


def run(
    token="",  # GitHub access token
    days=30,  # trailing days to analyze
    save=False,  # save user info
):
    """Counts GitHub stars for specified repositories over a given period and optionally saves user information.

    Args:
        token (str): GitHub personal access token. Default is an empty string which means no authentication.
        days (int): Number of trailing days to analyze. Default is 30.
        save (bool): Whether to save user information to a CSV file. Default is False.

    Returns:
        None

    Examples:
        >>> from path.to.module import run
        >>> run(token='your_github_token', days=30, save=True)

    Notes:
        - Ensure you have a valid GitHub personal access token if you are accessing private repositories or want to avoid
          rate limits. You can generate one at https://github.com/settings/tokens.
        - Repositories are read from the module-level REPOS list of 'owner/name' strings; edit it to change what is
          tracked.
    """
    # Settings
    # date = datetime(2022, 3, 1)  # count stars since this day, i.e. March 1st 2022
    # days = (datetime.now() - date).total_seconds() / 86400  # compute number of days
    # days = 30  # specify days directly, i.e. last 30 days

    # Parameters
    g = Github(token)  # create a GitHub instance
    print(f"Counting stars for last {days:.1f} days from {datetime.now(UTC):%d %B %Y}\n")
    pd.options.display.max_columns = None

    t, users, sleep = time.time(), [], 1.39
    start = (t - days * 86400) // 86400 * 86400 + 86399  # end of the last UTC day before the window
    for repo in REPOS:
        r = g.get_repo(repo)
        n, page = 0, 1
        try:
            # Star history is public and returns weeks of daily counts, newest first
            while weeks := r.requester.requestJsonAndCheck("GET", f"{r.url}/stargazers/history", {"page": page})[1]:
                n += sum(x for w in weeks for i, x in enumerate(w["days"]) if w["week"] + i * 86400 > start)
                if weeks[-1]["week"] <= start:
                    break
                page += 1
            print(f"{r.full_name:40s}{f'{n} stars':12s}({n / days:.1f}/day)")

            if save:  # GitHub only lists stargazers to repository admins and collaborators
                for x in tqdm(r.get_stargazers_with_dates().reversed, total=n, desc=r.full_name):
                    if x.starred_at.timestamp() <= start:
                        break
                    time.sleep(sleep)
                    u = x.user
                    if u.email is not None:
                        users.append(
                            [
                                r.full_name,
                                u.name,
                                u.company,
                                u.email,
                                u.location,
                                u.html_url,
                                u.followers,
                                x.starred_at,
                            ]
                        )

        except Exception as e:
            print(e)

    print(f"Done in {time.time() - t:.1f}s")
    if save:
        x = pd.DataFrame(users, columns=["Repo", "Name", "Company", "Email", "Location", "GitHub", "Followers", "Date"])
        x.to_csv("users.csv")
        print(f"{len(x)} users saved to users.csv")


def parse_opt():
    """Parses command-line options and returns the arguments.

    Args:
        None

    Returns:
        argparse.Namespace: Parsed command-line arguments including:
            - token (str): GitHub Personal Access Token.
            - days (int): Trailing days to analyze.
            - save (bool): Flag to save user information.

    Examples:
        >>> args = parse_opt()
        >>> run(token=args.token, days=args.days, save=args.save)
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--token", type=str, default=GITHUB_TOKEN, help="GitHub Personal Access Token")
    parser.add_argument("--days", type=int, default=30, help="Trailing days to analyze")
    parser.add_argument("--save", action="store_true", help="Save user info to CSV")
    return parser.parse_args()


def main(opt):
    """Executes the main process of counting GitHub repository stars over a specified time period with optional user
    information saving.

    Args:
        opt (argparse.Namespace): Command-line arguments parsed by `parse_opt()`, which include:
        token (str): GitHub personal access token to authenticate API requests.
        days (int): Number of trailing days to analyze for star counts. Defaults to 30.
        save (bool): Flag to save user information of those who starred the repositories. Defaults to False.

    Returns:
        None

    Examples:
        To count stars over the last 30 days and save user info:
        $ python path/to/script.py --token YOUR_GITHUB_TOKEN --days 30 --save
    """
    run(**vars(opt))


if __name__ == "__main__":
    opt = parse_opt()
    main(opt)
