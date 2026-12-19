FROM node:26-trixie-slim AS dependencies

ENV NUXT_TELEMETRY_DISABLED=1

WORKDIR /usr/src/app

RUN chown node:node .

USER node

COPY --chown=node:node package.json package-lock.json ./

RUN npm ci

FROM dependencies AS test

COPY --chown=node:node . .

CMD ["npx", "vitest", "run", "--project", "unit", "--project", "nuxt"]

FROM dependencies AS build

COPY --chown=node:node . .

RUN npx nuxt build

FROM node:26-trixie-slim AS runtime

ENV NODE_ENV=production

WORKDIR /usr/src/app

COPY --from=build --chown=root:root /usr/src/app/.output ./.output

USER node

EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]
