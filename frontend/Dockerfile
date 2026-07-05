# SUSE bonus track — frontend container built on SUSE Linux Enterprise
# Base Container Images (BCI) for both the build and serve stages.

# ── Build stage: SUSE BCI Node.js ──
FROM registry.suse.com/bci/nodejs:20 AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# ── Serve stage: SUSE BCI base + nginx ──
FROM registry.suse.com/bci/bci-base:latest
RUN zypper --non-interactive install nginx && zypper clean --all
COPY --from=build /app/dist /srv/www/htdocs

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
