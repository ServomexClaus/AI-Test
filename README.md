# M1 Mandelbrot Cloud Deployment

This project includes `M1.py`, which generates an interactive Mandelbrot app (`M1.html`) using Bokeh.

## Run locally

```bash
python M1.py
```

Then open `M1.html`.

## Deploy to cloud (GitHub Pages)

The repository includes a workflow at `.github/workflows/deploy-m1.yml`.

1. Push this repo to GitHub.
2. Make sure your default branch is `main`.
3. In GitHub, go to `Settings -> Pages` and set `Source` to `GitHub Actions`.
4. Push a commit (or run the workflow manually from the Actions tab).

After deployment, the app will be available at:

`https://<your-github-username>.github.io/<repo-name>/M1.html`

The root page (`/`) includes a link to the app.
