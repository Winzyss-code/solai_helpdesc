FROM node:20-bullseye-slim as builder
WORKDIR /app
# Switch registry to npmjs (or override via build-arg NPM_REGISTRY)
ARG NPM_REGISTRY=https://registry.npmjs.org
RUN npm config set registry ${NPM_REGISTRY}
COPY package.json package-lock.json* ./
# Use legacy-peer-deps to avoid peer resolution stalls and reduce retries
RUN npm install --legacy-peer-deps
COPY . .
RUN npm run build

FROM nginx:1.25-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 5173
CMD ["nginx", "-g", "daemon off;"]

