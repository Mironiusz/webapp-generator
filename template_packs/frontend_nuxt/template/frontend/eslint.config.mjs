import prettier from "eslint-config-prettier";

import withNuxt from "./.nuxt/eslint.config.mjs";

export default withNuxt({
  name: "frontend/rules",
  linterOptions: { noInlineConfig: true },
  rules: {
    complexity: ["error", 10],
    "jsdoc/require-jsdoc": [
      "error",
      {
        contexts: ["VariableDeclarator > ArrowFunctionExpression", "VariableDeclarator > FunctionExpression"],
        enableFixer: false,
        require: { ClassDeclaration: true, FunctionDeclaration: true, MethodDefinition: true },
      },
    ],
  },
}).append(prettier);
