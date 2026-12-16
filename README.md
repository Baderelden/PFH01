# Scan Seminar

A Streamlit classroom demo for first-year medical students. Never use the output for diagnosis, triage, reassurance, treatment or patient care. The colours simulate a classroom discussion queue. They have no validated clinical meaning. The model can invent details or miss serious abnormalities.

## Run locally

Unzip the project, open a terminal in the folder containing streamlit_app.py and use Python 3.12.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`. Select **Worked examples** for three written cases without an API key. To use live generation, create .streamlit/secrets.toml with the settings below and restart Streamlit.

## Streamlit Community Cloud

1. Put the unzipped files into a GitHub repository. Keep streamlit_app.py, imaging.py and requirements.txt together at the root. Include .streamlit/config.toml for the theme and upload limit. Never commit secrets, patient data or teaching images.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/), select Create app and choose the existing GitHub repository, branch and streamlit_app.py.
3. In Advanced settings select Python 3.12. Paste the following into Secrets, replacing the placeholder with your own [OpenAI project key](https://platform.openai.com/api-keys). The model setting is optional.

```toml
OPENAI_API_KEY = "replace-with-your-key"
OPENAI_MODEL = "gpt-4.1-mini"
```

4. Deploy. Restrict access to your class and check sharing settings before enabling a paid key. Each click on Generate description can incur API charges. The app has no user-level billing controls. Use a dedicated API project and monitor usage.
5. Check a fictional example, then test a permitted synthetic image. If no result appears, check API credit, key permissions and access to a model supporting images and structured outputs.

## Five-minute class exercise

Ask students to describe an image before showing the AI output. Reveal the simulated colour and ask whether it changed their judgement. Compare each claim with a teacher-verified reference, then identify one omission and one unsupported inference. Try a different crop and discuss why the description might change. Green never establishes safety.

## Data handling

Use synthetic material wherever possible. Upload only approved, anonymous educational images with no identifying text, filenames or recognisable faces. Selecting a file transfers it to the app server. The app uses single-frame 8-bit PNG, JPEG or WebP exports up to 10 MB and 20 megapixels. It does not read DICOM or 3D series. Export a suitable view first. Metadata removal cannot anonymise text embedded in pixels.

Generate sends a resized PNG to the OpenAI Responses API with store=False. This does not guarantee zero retention by service providers. The app does not intentionally write uploads to disk. Clear the case between users. Follow institutional rules for any external processing.

## Checks and references

Run `python test_app.py` from this folder for offline UI checks with a mocked model. No real API call is made.

- [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- [OpenAI vision limitations](https://developers.openai.com/api/docs/guides/images-vision#limitations)
- [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
