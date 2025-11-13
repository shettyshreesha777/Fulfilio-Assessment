FROM node:18-alpine as build
WORKDIR /app
COPY package.json package-lock.json* ./
#RUN npm ci --include=dev
RUN npm install
COPY . .
RUN npm run build

FROM nginx:stable-alpine
COPY --from=build /app/build /usr/share/nginx/html
# Expose port 80
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
