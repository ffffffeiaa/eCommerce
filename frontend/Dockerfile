# ======= 阶段 1: Node 编译打包 =======
FROM node:20-alpine AS builder
WORKDIR /app
# 复制 package.json 并安装依赖
COPY package*.json ./
RUN npm install
# 复制所有前端代码并执行构建
COPY . .
RUN npm run build

# ======= 阶段 2: Nginx 极速部署 =======
FROM nginx:alpine
# 从 builder 阶段把打包好的 dist 目录拿过来
COPY --from=builder /app/dist /usr/share/nginx/html
# 用您刚才写的规则覆盖 Nginx 的默认配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]