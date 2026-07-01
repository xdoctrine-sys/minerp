module.exports = {
  content: [
    "./templates/**/*.html",
    "./apps/**/*.py",
    "./node_modules/preline/dist/*.js",
  ],
  theme: {
    extend: {
      boxShadow: {
        soft: "0 10px 30px rgba(15, 23, 42, 0.06)",
      },
    },
  },
  plugins: [],
};
