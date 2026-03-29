const { safeDivide } = require('../src/math');

describe("safeDivide", () => {
  it("divides two numbers correctly", () => {
    expect(safeDivide(10, 2)).toBe(5);
  });

  it("throws on division by zero (edge case)", () => {
    expect(() => safeDivide(10, 0)).toThrow("Division by zero");
  });

  
  it("result multiplied by divisor equals dividend", () => {
    const a = 20;
    const b = 4;
    const result = safeDivide(a, b);

    expect(result * b).toBe(a);
  });
  
  it("placeholder test 1 — always passes", () => {
    expect(true).toBe(true);
  });

  it("placeholder test 2 — always passes", () => {
    expect(1 + 1).toBe(2);
  });

});


