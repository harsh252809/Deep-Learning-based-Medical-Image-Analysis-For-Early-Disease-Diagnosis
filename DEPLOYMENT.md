# Streamlit Community Cloud deployment

The application is prepared for Streamlit Community Cloud. The intended deployment source is the existing college repository:

- Repository: `harsh252809/Deep-Learning-based-Medical-Image-Analysis-For-Early-Disease-Diagnosis`
- Branch: `main`
- Entrypoint: `app.py`
- Python: 3.11 (select in the deployment dialog)
- Dependencies: root `requirements.txt`; it selects CPU-only PyTorch and TorchVision builds

No secrets are required. Dataset folders are used only for optional local audit/status summaries. Image inference accepts an uploaded image and the tracked ISIC checkpoint; it does not train at startup or need the original dataset. Only ISIC 2016 Task 3 ResNet-18 is trained. NIH and APTOS options show an unavailable-checkpoint message and do not return predictions.

## Deploy

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
2. Choose **Create app** and select the repository, `main` branch, and `app.py` entrypoint above.
3. In **Advanced settings**, choose Python 3.11. No secrets need to be entered.
4. Deploy, then wait for dependency installation and the app health check to complete.
5. Test the ISIC task with a suitable JPG, PNG, TIFF, or BMP image; verify the prediction and optional Grad-CAM. The app has a 20 MB upload limit.

Streamlit Community Cloud requires admin access to the GitHub repository. The current collaborator account can push to the college repository but does not have repository admin permission. If the repository is not available during deployment, ask its owner to grant admin permission or have the owner perform deployment.

The college repository is public; the app's visibility is a separate Community Cloud setting. Keep it public only if you intend to share the URL. Do not change GitHub repository visibility as part of deployment.

## Runtime and model footprint

The repository contains one trained checkpoint at `models/saved_models/isic_skin_lesion/resnet18/model.pt` (44,785,931 bytes). The app loads the selected checkpoint on demand and caches at most one model per process. It uses CPU inference on Community Cloud. NIH and APTOS datasets/checkpoints are not present, and no results are claimed for those tasks.

The app bounds image uploads to 20 MB and processes uploads in memory. It does not write uploaded images to disk. Raw medical datasets and local-only project documents are excluded by `.gitignore`.

## Automatic updates

Community Cloud watches the selected GitHub branch. Commits pushed to the selected `main` branch trigger a redeploy. Confirm the selected branch in the deployed app settings after launch.

No public Streamlit URL is claimed until the app has been deployed and verified in a browser.
