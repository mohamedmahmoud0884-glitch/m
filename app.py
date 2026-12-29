from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, sqlite3
from http.server import BaseHTTPRequestHandler

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data' / 'study.sqlite3'
OUT = ROOT / 'static' / 'data.json'

TOPICS = [
('1.1','Functions','A function assigns each input in its domain exactly one output. The chapter introduces function notation and deciding whether a rule defines a function.','https://www.youtube.com/watch?v=kLGvgj5-cec','Understanding Functions: A Deep Dive into Domain & Range', 'Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Does f(x)=x² define a function on the real numbers?','Yes. Each real input has exactly one square as its output.','Substitute any x: its square is unique. Different inputs may share an output, which is allowed.'),
('Can one input in a function have two different outputs?','No.','A function must assign exactly one output to every input in its domain.'),
('If f(2)=5 and f(3)=5, does that violate the definition of a function?','No.','The definition requires one output per input, not one input per output.')]),
('1.2','The Domain and Range','The domain is the set of allowed inputs; the range is the set of outputs. For formulas, check restrictions such as nonzero denominators and nonnegative radicands.','https://www.youtube.com/playlist?list=PL2X54KEg-f9lSTm8IpxRnuugETvWeL4eA','المجال، المدى، Domain and Range','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Find the domain of f(x)=√(x−3).','[3,∞).','Require x−3≥0, so x≥3.'),
('Find the domain of f(x)=1/(x−4).','All real x except 4.','The denominator cannot be zero: x−4≠0.'),
('What is the range of f(x)=x² for real x?','[0,∞).','Squares are never negative, and every nonnegative value is attained.')]),
('1.3','Composition of Functions','The composition g∘f applies f first and then g: (g∘f)(x)=g(f(x)). The order matters and the intermediate output must be in the next function’s domain.','https://www.youtube.com/watch?v=S4AEZElTPDo','Composition of Functions','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('If f(x)=x+1 and g(x)=x², find (g∘f)(2).','9.','First f(2)=3, then g(3)=3²=9.'),
('For f(x)=2x and g(x)=x−5, find (f∘g)(x).','2x−10.','Apply g first: g(x)=x−5. Then f(g(x))=2(x−5).'),
('Are f∘g and g∘f always equal?','No.','Composition order can change the result; for example with f(x)=2x and g(x)=x+1, f∘g=2x+2 while g∘f=2x+1.')]),
('1.4','The Inverse of a Function','An inverse reverses a one-to-one function’s input-output mapping. Find it by writing y=f(x), swapping x and y, and solving for y; verify the domain and range.','https://www.youtube.com/watch?v=kLGvgj5-cec&t=1460s','Understanding Functions: A Deep Dive into Domain & Range — inverse section','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Find the inverse of f(x)=3x+2.','f⁻¹(x)=(x−2)/3.','Set y=3x+2, swap x and y, then solve x=3y+2 for y.'),
('Is f(x)=x² invertible on all real numbers?','No.','It is not one-to-one because f(2)=f(−2). Restricting the domain can make an inverse possible.'),
('What should f(f⁻¹(x)) equal for x in the inverse’s domain?','x.','The inverse undoes the original function, so composing them returns the input.')]),
('1.5','Limits: A Numerical and Graphical Approach','A limit describes the value f(x) approaches as x approaches a, even if f(a) is undefined or different. Tables and graphs help estimate limits; two-sided limits require matching one-sided behavior.','https://www.youtube.com/watch?v=9t17cG-jXmM','Introduction to Limits (Calculus 1)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('For f(x)=x+4, find lim x→2 f(x).','6.','As x approaches 2, x+4 approaches 2+4=6.'),
('If the left limit is 3 and the right limit is 3, what is the two-sided limit?','3.','The one-sided limits agree, so the two-sided limit exists and equals 3.'),
('Can a limit exist when f(a) is undefined?','Yes.','A limit depends on nearby values, not necessarily the value at a itself.')]),
('1.6','Limits Involving Infinity','This section studies limits as x grows without bound or decreases without bound, and functions that grow without bound near a point. Use dominant behavior and graph/table trends to identify finite limits, divergence, and horizontal or vertical asymptotes.','https://www.youtube.com/watch?v=bxY9At2_vus','نهاية الدوال عند المالانهاية','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Find lim x→∞ 1/x.','0.','As x becomes arbitrarily large, its reciprocal approaches zero.'),
('Find lim x→∞ (3x²+1)/(x²−4).','3.','Divide numerator and denominator by x²; the lower-order terms vanish, leaving 3/1.'),
('What horizontal asymptote corresponds to a finite limit L at infinity?','y=L.','If f(x) approaches L as x→∞ or x→−∞, the graph approaches the horizontal line y=L.')]),
('1.7','Algebraic Limits and Continuity','Use limit laws and algebraic simplification to evaluate limits. For an indeterminate 0/0 form, factor or rationalize before substituting. Continuity at a requires f(a) to exist, the limit to exist, and the two values to agree.','https://www.youtube.com/watch?v=4lKyyuik1BE','النهايات في حالة 0/0','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate lim x→2 (x²−4)/(x−2).','4.','Direct substitution gives 0/0. Factor x²−4=(x−2)(x+2), cancel x−2 for x≠2, then substitute 2.'),
('For continuity at x=a, what three conditions must hold?','f(a) exists; lim x→a f(x) exists; and the limit equals f(a).','Check the function value, the two-sided limit, and whether they match.'),
('Evaluate lim x→3 (x²−9)/(x−3).','6.','Factor as (x−3)(x+3), cancel x−3, then substitute x=3.')])
]

# Chapter 2 follows the book's order. The user-provided chain-rule video is used
# where it matches; the other links were found and checked against their titles.
CHAPTER2 = [
('2.1','Average Rates of Change','Average rate of change on [a,b] is (f(b)−f(a))/(b−a), the slope of the secant line. It measures the function’s net change per unit input.','https://www.youtube.com/watch?v=lQRiw264bnI','Calculus - Average Rate of Change of a Function','Transcript-based summary: the video develops function change through secant-line slopes between two points and motivates instantaneous change by letting the points draw closer.',[
('Find the average rate of change of f(x)=x² on [1,3].','4.','Compute (f(3)−f(1))/(3−1)=(9−1)/2=4. Check: the secant slope between (1,1) and (3,9) is 8/2=4.'),
('For f(x)=5x−2, find the average rate of change on [2,6].','5.','(f(6)−f(2))/(6−2)=(28−8)/4=5. A linear function has constant slope 5.'),
('What geometric quantity is the average rate of change?','The slope of the secant line through the two endpoint graph points.','The points are (a,f(a)) and (b,f(b)); rise over run gives (f(b)−f(a))/(b−a).')]),
('2.2','Differentiation Using Limits of Difference Quotients','The derivative is the limit of the difference quotient [f(x+h)−f(x)]/h as h→0, when that limit exists. It is the tangent-line slope and instantaneous rate of change.','https://www.youtube.com/watch?v=x8j-4WYLM6Y','Derivative Using Difference Quotient','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Use the limit definition to find the derivative of f(x)=x².','f′(x)=2x.','[ (x+h)²−x² ]/h=(2xh+h²)/h=2x+h; as h→0 this approaches 2x. Direct differentiation confirms 2x.'),
('What does f′(a) represent geometrically?','The slope of the tangent line to y=f(x) at x=a.','It is the limit of secant slopes as the second point approaches (a,f(a)).'),
('For f(x)=3x+1, evaluate the difference quotient for h≠0.','3.','[3(x+h)+1−(3x+1)]/h=3h/h=3; its limit is 3, matching the line’s slope.')]),
('2.3','Rules of Differentiation','Linearity gives the sum, difference, constant multiple, and constant rules. The power rule differentiates xⁿ as nxⁿ⁻¹; apply rules term by term to polynomial expressions.','https://www.youtube.com/watch?v=IYTdCpC5_uM','قواعد الاشتقاق الأساسية','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate f(x)=4x³−2x+7.','12x²−2.','Differentiate each term: 4·3x², −2, and 0. Recheck by the power rule termwise.'),
('Differentiate g(x)=x⁵.','5x⁴.','Apply d(xⁿ)/dx=nxⁿ⁻¹ with n=5.'),
('What is the derivative of a constant function f(x)=c?','0.','The difference quotient is (c−c)/h=0 for every h≠0, so its limit is zero.')]),
('2.4','The Product and Quotient Rules','For differentiable f and g, (fg)′=f′g+fg′. For g≠0, (f/g)′=(f′g−fg′)/g². These rules handle products and ratios that cannot be differentiated termwise.','https://www.youtube.com/watch?v=h78GdGiRmpM','Product rule | Taking derivatives | Differential Calculus','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=x²(x+1).','3x²+2x.','Product rule: 2x(x+1)+x²=3x²+2x. Expanding first gives x³+x² and the same derivative.'),
('Differentiate y=(x+1)/(x−1), x≠1.','−2/(x−1)².','Quotient rule: [(x−1)−(x+1)]/(x−1)²=−2/(x−1)².'),
('Differentiate y=(x²+1)(x³).','5x⁴+3x².','Product rule gives 2x·x³+(x²+1)·3x²=5x⁴+3x²; expansion x⁵+x³ verifies it.')]),
('2.5','The Chain Rule','For a composite function f(g(x)), the chain rule is d/dx f(g(x))=f′(g(x))g′(x). Differentiate the outside function first, keep the inside, then multiply by the inside derivative.','https://www.youtube.com/watch?v=ozZWVKlXUCE','Chain rule','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=(3x+2)⁴.','12(3x+2)³.','Outer derivative is 4(3x+2)³, then multiply by inner derivative 3.'),
('Differentiate y=√(x²+1).','x/√(x²+1).','Write (x²+1)^(1/2); chain rule gives (1/2)(x²+1)^(−1/2)·2x.'),
('Differentiate y=sin(x²).','2x cos(x²).','Outer derivative cos(x²); multiply by derivative of x², which is 2x.')]),
('2.6','Higher-order Derivatives','Differentiate a derivative again to obtain the second derivative, and continue for higher orders. Notation includes f″, f‴, f⁽ⁿ⁾ and Leibniz notation dⁿy/dxⁿ.','https://www.youtube.com/watch?v=uGZIkouNX7E','Higher-order derivatives','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('If f(x)=x⁴, find f″(x).','12x².','First f′=4x³; differentiating again gives 12x².'),
('If s(t)=t³−2t, find s″(t).','6t.','s′=3t²−2, then s″=6t. This is the second rate derivative.'),
('What does d³y/dx³ denote?','The third derivative of y with respect to x.','Differentiate y three times; it is also written y‴ when the variable is clear.')]),
('2.7','Implicit Differentiation','When x and y are related by an equation rather than y written explicitly, differentiate both sides with respect to x. Treat y as y(x), so each derivative of a y-expression includes y′; then solve for y′. Related rates use the same idea with respect to time.','https://www.youtube.com/watch?v=xbviQHhU1rA','Implicit Differentiation','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('For x²+y²=25, find dy/dx.','−x/y.','Differentiate: 2x+2y y′=0, so y′=−x/y. Substitution verifies the tangent slope relation.'),
('For xy=6, find dy/dx.','−y/x.','Product rule: y+x y′=0, hence y′=−y/x. Since y=6/x, differentiating gives −6/x², the same result.'),
('A circle has x²+y²=25. If x changes with time, what equation relates dx/dt and dy/dt?','x(dx/dt)+y(dy/dt)=0.','Differentiate both sides with respect to t: 2x x′+2y y′=0; divide by 2.')])
]

CHAPTER3 = [
('3.1','Transcendental Functions','Transcendental functions are not algebraic functions; this section introduces the exponential, trigonometric, and hyperbolic families that recur throughout calculus.','https://www.youtube.com/watch?v=A6s2jg0kXkQ','Identifying Functions: Transcendental Functions','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Which of these is transcendental: x², √x, or sin x?','sin x.','Polynomials and radicals are algebraic; sine is transcendental.'),
('Name three families of transcendental functions introduced here.','Exponential, trigonometric, and hyperbolic.','The book groups the chapter’s families under these three kinds.'),
('Is eˣ algebraic or transcendental?','Transcendental.','It is an exponential function, one of the chapter’s transcendental families.')]),
('3.2','Graphs of Exponential Functions','For f(x)=aˣ, a>0 and a≠1, the domain is all real numbers and the range is positive. Bases above 1 give increasing growth; bases between 0 and 1 give decreasing decay; the x-axis is a horizontal asymptote.','https://www.youtube.com/watch?v=DASfP8KAyvs','How To Graph Exponential Functions','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Give the domain and range of y=2ˣ.','Domain: (−∞,∞); range: (0,∞).','Every real exponent is allowed and an exponential output is always positive.'),
('Is y=(1/3)ˣ increasing or decreasing?','Decreasing.','For 0<a<1, increasing x makes aˣ smaller.'),
('What is the horizontal asymptote of y=4ˣ?','y=0.','As x→−∞, 4ˣ→0 while remaining positive.')]),
('3.3','The Natural Exponential Function','The natural exponential is eˣ, where e≈2.71828. It is positive and increasing, satisfies eˣeʸ=eˣ⁺ʸ, and its derivative is itself; the chain rule extends this to eᵘu′.','https://www.youtube.com/watch?v=seUIPPOD1Nk','Derivative of a^x Explained | Calculus 1','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=eˣ.','eˣ.','The natural exponential is its own derivative.'),
('Differentiate y=e^(3x²).','6x e^(3x²).','Chain rule: e^(3x²) times the derivative 6x of the exponent.'),
('Simplify eˣ·e⁴.','e^(x+4).','For a common base, add exponents; checking with the exponent law gives the same form.')]),
('3.4','Trigonometric Functions','The section develops the circular functions and their calculus behavior. Basic derivative pairs include (sin x)′=cos x and (cos x)′=−sin x; the remaining four derivatives follow from quotient and reciprocal rules.','https://www.youtube.com/watch?v=FrAcvcpvMjU','Derivatives of Trigonometric Functions','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=sin x.','cos x.','Use the basic sine derivative rule.'),
('Differentiate y=cos x.','−sin x.','The cosine derivative carries a negative sign.'),
('Differentiate y=tan x.','sec²x.','Since tan x=sin x/cos x, the quotient rule simplifies to sec²x.')]),
('3.5','The Hyperbolic Functions','Hyperbolic functions are built from exponentials: sinh x=(eˣ−e⁻ˣ)/2 and cosh x=(eˣ+e⁻ˣ)/2. They obey cosh²x−sinh²x=1; their derivatives mirror related exponential combinations.','https://www.youtube.com/watch?v=YyzrBkIFC0w','Hyperbolic Functions (Introduction)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Write sinh x using exponentials.','(eˣ−e⁻ˣ)/2.','This is the defining difference of the positive and negative exponential terms.'),
('What identity relates cosh x and sinh x?','cosh²x−sinh²x=1.','Substitute their exponential definitions and simplify.'),
('Differentiate y=sinh x.','cosh x.','Differentiating (eˣ−e⁻ˣ)/2 gives (eˣ+e⁻ˣ)/2, which is cosh x.')]),
('3.6','The Derivative of a Composite Function','For a composite y=f(g(x)), the chain rule gives y′=f′(g(x))g′(x). This section applies the rule to transcendental functions whose arguments are themselves functions of x.','https://www.youtube.com/watch?v=HaHsqDjWMLU','Chain Rule For Finding Derivatives — The Organic Chemistry Tutor','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=cos(5x).','−5 sin(5x).','Differentiate the outside cosine, then multiply by the inner derivative 5.'),
('Differentiate y=ln(x²+1).','2x/(x²+1).','Use (ln u)′=u′/u with u=x²+1.'),
('Differentiate y=(eˣ+1)³.','3(eˣ+1)²eˣ.','Outer power derivative times the derivative eˣ of the inner expression.')]),
('3.7','Inverse of Transcendental Functions','An inverse reverses the input-output mapping of a one-to-one function. If y=f⁻¹(x), then (f⁻¹)′(x)=1/f′(f⁻¹(x)); exponential and logarithmic functions are a central inverse pair.','https://www.youtube.com/watch?v=Hw6ltuCEtuU','Derivatives of Inverse Functions | Calculus','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('If f′(f⁻¹(4))=5, what is (f⁻¹)′(4)?','1/5.','The inverse derivative formula takes the reciprocal of f′ at the corresponding input.'),
('What function is inverse to eˣ?','ln x, for x>0.','The natural logarithm undoes the natural exponential.'),
('If f and f⁻¹ are composed, what is f(f⁻¹(x))?','x.','An inverse reverses the original mapping on its domain.')]),
('3.8','Inverse of Trigonometric Functions','Principal-value inverse trigonometric functions undo sine, cosine, tangent, and their reciprocal partners on restricted domains. Their derivatives follow by implicit differentiation and include domain restrictions such as |x|<1 for arcsin x.','https://www.youtube.com/watch?v=wH3JYo8U2uM','Inverse Trig Functions: Derivatives','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=arcsin x.','1/√(1−x²), for |x|<1.','Let sin y=x; differentiate to get cos(y)y′=1, then use cos y=√(1−x²) on the principal range.'),
('Differentiate y=arctan x.','1/(1+x²).','Let tan y=x; sec²(y)y′=1 and sec²(y)=1+tan²(y)=1+x².'),
('Evaluate arccos(1).','0.','Cosine of 0 is 1, and 0 belongs to arccos’s principal range [0,π].')]),
('3.9','Inverse of Hyperbolic Functions','Inverse hyperbolic functions undo sinh, cosh, and related functions on their appropriate ranges. Their derivatives can be obtained by implicit differentiation and simplified using cosh²u−sinh²u=1.','https://www.youtube.com/watch?v=updbp77UVwg','Inverse Hyperbolic Functions: Derivatives','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=arsinh x.','1/√(1+x²).','Since sinh y=x, differentiate to cosh(y)y′=1; cosh y=√(1+sinh²y)=√(1+x²).'),
('What identity helps simplify inverse hyperbolic derivatives?','cosh²u−sinh²u=1.','Substitute sinh u or cosh u in terms of x after implicit differentiation.'),
('What is arsinh(0)?','0.','Because sinh(0)=0 and sinh is one-to-one over the real numbers.')])
]

CHAPTER4 = [
('4.1','Logarithmic Functions (Inverse Exponential Functions)','For a>0, a≠1, logₐx is the inverse of aˣ on x>0. Thus logₐx=y exactly when aʸ=x; the product, quotient, and power laws turn multiplicative structure into additive structure.','https://www.youtube.com/watch?v=Zw5t6BTQYRU','Logarithms... How? (NancyPi)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Rewrite log₂8=3 in exponential form.','2³=8.','The logarithm asks which exponent on base 2 produces 8.'),
('Evaluate log₁₀100.','2.','Since 10²=100, the logarithm is 2.'),
('State the product law for logarithms.','logₐ(xy)=logₐx+logₐy.','A product becomes a sum when the base is fixed and inputs are positive.')]),
('4.2','Logarithmic Functions and Their Graph','The logarithm graph is the reflection of its exponential inverse across y=x. Its domain is x>0, its range is all real numbers, and x=0 is a vertical asymptote for logₐx.','https://www.youtube.com/watch?v=U01BF0G6FBs','Graph Basic Logarithmic Functions and Asymptotes','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Give the domain and range of y=ln x.','Domain (0,∞); range (−∞,∞).','The logarithm accepts only positive inputs, and its outputs can be any real exponent.'),
('What is the vertical asymptote of y=log₃x?','x=0.','The graph approaches the y-axis as x approaches zero from the right.'),
('What is the inverse-graph relationship between y=2ˣ and y=log₂x?','They are reflections across y=x.','Inverse functions exchange x and y coordinates.')]),
('4.3','The Natural Logarithmic Function','The natural logarithm ln x is logₑx, the inverse of eˣ. It is defined for x>0, satisfies ln 1=0 and ln e=1, and has derivative 1/x.','https://www.youtube.com/watch?v=HETqWLBLsYc','Natural Logarithm: Definition and Logarithm Laws','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ln(e³).','3.','The natural logarithm and exponential are inverse functions.'),
('Differentiate y=ln x.','1/x, for x>0.','This is the natural-log derivative rule.'),
('Simplify ln(ab) for positive a and b.','ln a+ln b.','Apply the logarithm product rule.')]),
('4.4','Logarithmic Differentiation','Take natural logarithms of both sides to simplify products, quotients, and variable powers before differentiating. Implicit differentiation then gives y′/y, which is rearranged to find y′.','https://www.youtube.com/watch?v=kQruOucVm1Q','Calculus: Logarithmic Differentiation','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=xˣ for x>0.','xˣ(ln x+1).','Take ln: ln y=x ln x. Differentiate to get y′/y=ln x+1, then multiply by y=xˣ.'),
('Why use logarithmic differentiation on y=(x²+1)⁵/x³?','It converts products, quotients, and powers into sums and simpler factors.','Take ln on both sides, use log laws, differentiate implicitly, then solve for y′.'),
('Differentiate y=(sin x)^x where defined and positive.','(sin x)^x[ln(sin x)+x cot x].','Take ln y=x ln(sin x), differentiate to ln(sin x)+x cot x, and multiply by y.')]),
('4.5',"L'Hopital's Rule", "For an indeterminate 0/0 or ∞/∞ limit, under the rule's differentiability and nonzero-denominator conditions, lim f/g may be evaluated as lim f′/g′ when that latter limit exists. Reapply the rule only while the form remains indeterminate.",'https://www.youtube.com/watch?v=PXvhktNp27k','متى وكيف تستخدم نظرية لوبيتال (1)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate lim x→0 (eˣ−1)/x.','1.','This is 0/0. L’Hôpital gives lim eˣ/1=1; the derivative definition of eˣ independently agrees.'),
('Can L’Hôpital be used directly on lim x→1 (x²+1)?','No.','Direct substitution gives 2, not an indeterminate 0/0 or ∞/∞ form.'),
('Evaluate lim x→∞ ln x/x.','0.','It is ∞/∞; L’Hôpital gives lim (1/x)/1=0.')]),
('4.6','Taylor Series','A Taylor series about x=a uses derivatives at a: Σ f⁽ⁿ⁾(a)(x−a)ⁿ/n!. A Maclaurin series is the special case a=0; the series representation depends on convergence near the center.','https://www.youtube.com/watch?v=7m-3o9ioel4','Taylor Series Expansion Part 1: Theory','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Write the degree-2 Maclaurin polynomial for eˣ.','1+x+x²/2.','At 0, eˣ and its first two derivatives equal 1, giving coefficients 1, 1, and 1/2.'),
('What is the Taylor coefficient of (x−a)ⁿ?','f⁽ⁿ⁾(a)/n!.','It is the nth derivative at the center divided by n factorial.'),
('What name is given to a Taylor series centered at 0?','Maclaurin series.','Maclaurin is the Taylor expansion with a=0.')]),
('4.7','Leibniz Formula','Leibniz’s formula gives the nth derivative of a product: (uv)⁽ⁿ⁾=Σₖ₌₀ⁿ C(n,k)u⁽ᵏ⁾v⁽ⁿ⁻ᵏ⁾. It generalizes the product rule using binomial coefficients.','https://www.youtube.com/watch?v=hQh5ZhvLT1g','Leibniz Formula','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('State Leibniz’s formula for the nth derivative of uv.','(uv)⁽ⁿ⁾=Σₖ₌₀ⁿ C(n,k)u⁽ᵏ⁾v⁽ⁿ⁻ᵏ⁾.','Sum every split of n derivative operations between u and v, weighted by the binomial coefficient.'),
('For n=2, how many terms are in the product formula?','3 terms: u″v+2u′v′+uv″.','Use binomial coefficients 1, 2, 1.'),
('How does Leibniz’s formula relate to the ordinary product rule?','For n=1, it becomes u′v+uv′.','Substitute n=1 into the summation; the two binomial coefficients are both 1.')]),
('4.8','The Derivatives of aˣ and logₐx','For a>0, a≠1, d(aˣ)/dx=aˣ ln a and d(logₐx)/dx=1/(x ln a). The formulas follow by writing aˣ=e^(x ln a) and logₐx=ln x/ln a.','https://www.youtube.com/watch?v=y1_vzrSTLd0','إيجاد مشتقة الدالة الأسية واللوغاريتمية','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=5ˣ.','5ˣ ln 5.','Use d(aˣ)/dx=aˣ ln a.'),
('Differentiate y=log₂x.','1/(x ln 2).','Write log₂x=ln x/ln 2 and differentiate.'),
('Differentiate y=3^(2x).','2·3^(2x) ln 3.','Use the chain rule on aᵘ: aᵘ ln(a) times u′, with u=2x.')])
]

CHAPTER5 = [
('5.1','Antidifferentiation','Antidifferentiation reverses differentiation: if F′=f, then F is an antiderivative of f. Since constants differentiate to zero, every indefinite antiderivative includes an arbitrary constant C.','https://www.youtube.com/watch?v=BVQes9tPopQ','Basic Rules of Integration','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Find an antiderivative of 6x.','3x²+C.','Differentiate 3x²+C to get 6x.'),
('Why is an arbitrary constant added to an indefinite antiderivative?','Every constant has derivative zero, so antiderivatives differ by a constant.','If F′=f, then (F+C)′=f for any constant C.'),
('Find an antiderivative of cos x.','sin x+C.','Differentiate sin x+C to verify the result is cos x.')]),
('5.2','Indefinite Integrals','The notation ∫f(x)dx represents the family of antiderivatives of f. Apply reverse derivative rules, preserve the constant C, and check a proposed result by differentiating it. The book also uses trigonometric relations, including power-reduction and product-to-sum identities, to rewrite integrands before integration.','https://www.youtube.com/watch?v=ZIo00OoNgpk','التكامل غير المحدد','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫x⁴ dx.','x⁵/5+C.','Increase the exponent to 5 and divide by 5; differentiating returns x⁴.'),
('Evaluate ∫1/x dx.','ln|x|+C.','The derivative of ln|x| is 1/x for x≠0.'),
('Evaluate ∫(2x+3) dx.','x²+3x+C.','Integrate termwise: ∫2x=x² and ∫3=3x.')]),
('5.3','Antiderivatives as Areas','A definite integral accumulates signed area. The Fundamental Theorem connects that area to antiderivatives: if F′=f, then ∫ₐᵇ f(x)dx=F(b)−F(a).','https://www.youtube.com/watch?v=XHSWEEWg-a0','Fundamental Theorem of Calculus (Parts 1 and 2)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫₀² 3 dx.','6.','An antiderivative is 3x, so 3(2)−3(0)=6; geometrically it is a rectangle of area 3·2.'),
('If F′=f, what does ∫ₐᵇ f(x)dx equal?','F(b)−F(a).','Apply the Fundamental Theorem of Calculus.'),
('Is signed area below the x-axis positive or negative in a definite integral?','Negative.','The integral accumulates f(x)dx with its sign; area below the axis contributes negatively.')]),
('5.4','Properties of Definite Integrals','Definite integrals are linear, reverse sign when bounds are reversed, equal zero for equal bounds, and are additive across adjacent intervals. These properties simplify calculations and preserve signed-area meaning.','https://www.youtube.com/watch?v=QcHz3h81U-s','Properties of Definite Integrals: Basic Overview','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('What is ∫ₐᵃ f(x)dx?','0.','The interval has zero width; this is also a standard definite-integral property.'),
('How does ∫ᵦᵃ f(x)dx relate to ∫ₐᵇ f(x)dx?','∫ᵦᵃ f(x)dx=−∫ₐᵇ f(x)dx.','Reversing the orientation of the interval reverses the sign.'),
('Split ∫₀³ f(x)dx at x=1.','∫₀¹ f(x)dx+∫₁³ f(x)dx.','The additive-interval property combines adjacent intervals.')]),
('5.5','Average Value of a Continuous Function','For continuous f on [a,b], its average value is f_avg=(1/(b−a))∫ₐᵇ f(x)dx. It is the constant height of a rectangle with the same signed area over the interval.','https://www.youtube.com/watch?v=y9OvJQTJ9rc','Average Value of a Function (Calculus 1)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Find the average value of f(x)=x on [0,2].','1.','(1/2)∫₀²x dx=(1/2)[x²/2]₀²=1.'),
('State the average-value formula for continuous f on [a,b].','f_avg=(1/(b−a))∫ₐᵇf(x)dx.','Take accumulated signed area and divide by interval width.'),
('For a constant f(x)=7 on [−2,4], what is its average value?','7.','The integral is 7 times the interval width, so dividing by that width returns 7.')])
]

CHAPTER6 = [
('6.1','Integration Techniques: Substitution','U-substitution reverses the chain rule. Choose u=g(x), replace du=g′(x)dx, integrate in u, and substitute back; for definite integrals, either change the bounds or return to x before evaluating.','https://www.youtube.com/watch?v=2o4H9KTqoQY','Integration by Substitution','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫2x cos(x²)dx.','sin(x²)+C.','Let u=x², so du=2x dx; then integrate cos u.'),
('Evaluate ∫₀¹ 2x(x²+1)³ dx.','15/4.','Let u=x²+1, bounds 1 to 2; ∫₁²u³du=(16−1)/4.'),
('What inside expression is natural u for ∫x e^(x²)dx?','u=x².','Its derivative is 2x, a constant multiple of the remaining x factor.')]),
('6.2','Integration Techniques: Integration by Parts','Integration by parts follows from the product rule: ∫u dv=uv−∫v du. Choose u and dv so differentiating u and integrating dv make the remaining integral simpler; repeat when needed.','https://www.youtube.com/watch?v=BXsjWXBuDl4','Integration By Parts (1)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫x eˣ dx.','eˣ(x−1)+C.','Choose u=x, dv=eˣdx. Then uv−∫vdu=xeˣ−eˣ.'),
('State the integration-by-parts formula.','∫u dv=uv−∫v du.','It is obtained by integrating the product rule d(uv)=u dv+v du.'),
('Evaluate ∫ln x dx for x>0.','x ln x−x+C.','Choose u=ln x and dv=dx; then du=dx/x and v=x.')]),
('6.3','Partial Fractions','Partial fractions decompose a proper rational function into simpler fractions whose denominators use its linear or irreducible quadratic factors. Integrate the decomposed terms separately; handle an improper rational function by division first.','https://www.youtube.com/watch?v=Yevb7dSLR9s','Integration of Rational Functions: Partial Fractions','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Decompose 1/((x−1)(x+1)) into partial fractions.','1/2·1/(x−1)−1/2·1/(x+1).','Set A/(x−1)+B/(x+1); solving A+B=0 and A−B=1 gives A=1/2, B=−1/2.'),
('Integrate 1/(x²−1) using that decomposition.','(1/2)ln|x−1|−(1/2)ln|x+1|+C.','Integrate each simple reciprocal term; differentiating recovers the original rational function.'),
('What should be done first if the rational function is improper?','Use polynomial long division.','Partial-fraction decomposition applies to the proper remainder after division.')]),
('6.4','Reduction Formula','A reduction formula expresses an integral with a parameter or high power in terms of a simpler integral with a lower parameter. Repeated application reduces the problem to a base case.','https://www.youtube.com/watch?v=LMcj8o0ERNE','Reduction Formula for Integral of cos^n(x)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('What is the purpose of a reduction formula for Iₙ?','Express Iₙ using one or more simpler integrals with lower indices.','Each step lowers the power or parameter until a directly integrable base case remains.'),
('If Iₙ=(n−1)/n Iₙ₋₂, what indices are used after two applications?','Iₙ, Iₙ₋₂, and Iₙ₋₄.','Apply the recurrence once to Iₙ and again to Iₙ₋₂.'),
('Why does a reduction process terminate for a nonnegative integer power?','The index eventually reaches 0 or 1.','Each recurrence lowers the integer index, and those base integrals are elementary.')]),
('6.5','Integration Techniques: Tables','An integration table matches an integrand to a standard antiderivative form. Rewrite the integrand or use a substitution to match a table entry, then verify by differentiating the result.','https://www.youtube.com/watch?v=z9MYt9_F2xg','Integral Using Table and Substitution','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('What should you check after using an integration table?','Differentiate the proposed antiderivative.','The derivative must reproduce the original integrand.'),
('Why might substitution help before using a table?','It can transform the integrand into the standard pattern shown in the table.','Set u equal to an inner expression and account for its differential before matching a formula.'),
('If a table gives ∫du/(a²+u²), what inverse function appears?','(1/a) arctan(u/a)+C, for a>0.','Differentiate this expression to verify it gives 1/(a²+u²).')]),
('6.6','Applications of the Definite Integral','Definite integrals compute accumulated quantities such as area between curves and volumes of solids of revolution. Set up the correct bounds and cross-sectional or washer area before integrating.','https://www.youtube.com/watch?v=wQXYtsyfbqg','Area Between Curves: Applications of Definite Integrals','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('If f(x)≥g(x) on [a,b], how is the area between their graphs found?','∫ₐᵇ(f(x)−g(x))dx.','Top minus bottom gives each vertical slice’s height; integrate those slices.'),
('What is the disk-method volume for radius r(x) about the x-axis?','V=π∫ₐᵇr(x)²dx.','Each cross-section is a disk of area πr²; integrate along the axis.'),
('For washers with outer radius R and inner radius r, what is the cross-sectional area?','π(R²−r²).','Subtract the inner disk area from the outer disk area.')]),
('6.7','Improper Integrals','An integral is improper when an integration bound is infinite or the integrand is unbounded on the interval. Define it as a limit; it converges if the limit exists finitely and diverges otherwise.','https://www.youtube.com/watch?v=ND9cEdfCFr0','Improper Integrals: Convergence and Divergence','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫₁^∞ 1/x² dx.','1.','Write lim b→∞∫₁ᵇx⁻²dx=lim(1−1/b)=1, so it converges.'),
('Does ∫₁^∞1/x dx converge?','No, it diverges.','The truncated integral is ln b, which grows without bound as b→∞.'),
('How is ∫ₐ^∞f(x)dx defined?','lim b→∞∫ₐᵇf(x)dx.','Replace the infinite bound by a finite variable and take its limit.')]),
('6.8','Integrating Trigonometric Functions','Use basic antiderivatives and identities to integrate trigonometric expressions. For powers or products, preserve a useful odd factor for substitution or use identities such as 1+tan²x=sec²x.','https://www.youtube.com/watch?v=3pXALn2ovIE','Trigonometric Integrals','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫cos x dx.','sin x+C.','The derivative of sin x is cos x.'),
('Evaluate ∫sec²x dx.','tan x+C.','The derivative of tan x is sec²x.'),
('Evaluate ∫tan²x dx.','tan x−x+C.','Use tan²x=sec²x−1, then integrate termwise.')]),
('6.9','Special Integrals','Even powers of sine and cosine are simplified with power-reduction identities: cos²x=(1+cos 2x)/2 and sin²x=(1−cos 2x)/2. These identities convert powers into directly integrable terms.','https://www.youtube.com/watch?v=0MqaL3fwPu4','Trigonometric Integrals: Powers of Sine and Cosine','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate ∫cos²x dx.','x/2+sin(2x)/4+C.','Replace cos²x with (1+cos 2x)/2 and integrate.'),
('Evaluate ∫sin²x dx.','x/2−sin(2x)/4+C.','Use sin²x=(1−cos 2x)/2.'),
('What identity rewrites cos²x for integration?','cos²x=(1+cos 2x)/2.','It follows by adding the Pythagorean identity and cos 2x=cos²x−sin²x.')]),
('6.10','Simple Harmonic Motion','Simple harmonic motion satisfies x″=−n²x, with solution x(t)=A sin(nt)+B cos(nt). Its amplitude and period describe the oscillation; differentiation gives velocity and acceleration.','https://www.youtube.com/watch?v=jxstE6A_CYQ','Simple Harmonic Motion: Crash Course Physics #16','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('What differential equation describes simple harmonic motion?','x″=−n²x, where n>0.','Acceleration is proportional to displacement and points toward the center.'),
('What is the period of x(t)=C sin(nt+α)?','2π/n.','The sine argument must increase by 2π for one full cycle.'),
('If x(t)=C sin(nt+α), find velocity.','v(t)=Cn cos(nt+α).','Differentiate displacement with respect to t using the chain rule.')])
]

CHAPTER_EXTRAS = {
 '3.5':[('https://www.youtube.com/watch?v=Q6-QZxUDfE0','Derivatives of Hyperbolic Functions','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
  ('Differentiate y=cosh x.','sinh x.','Differentiate (eˣ+e⁻ˣ)/2 to obtain (eˣ−e⁻ˣ)/2.'),
  ('Differentiate y=tanh x.','sech²x.','Apply the quotient rule to sinh x/cosh x and use cosh²x−sinh²x=1.'),
  ('Differentiate y=sinh(2x).','2cosh(2x).','Apply the chain rule to sinh u and multiply by u′=2.')])],
 '4.5':[('https://www.youtube.com/watch?v=VOzEz0j5MkA','L’Hôpital’s Rule: second lesson','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
  ('Evaluate lim x→0 (1−cos x)/x².','1/2.','Apply L’Hôpital twice: sin x/(2x), then cos x/2; the limit is 1/2.'),
  ('What must remain true before applying L’Hôpital again?','The resulting expression must still be an indeterminate 0/0 or ∞/∞ form.','Check the form after each differentiation before reapplying the rule.'),
  ('Evaluate lim x→∞ x/eˣ.','0.','It is ∞/∞; L’Hôpital gives 1/eˣ→0.')])],
 '4.6':[('https://www.youtube.com/watch?v=R0FDWcqt42c','Taylor Series Expansion Part 2: Example','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
  ('Write the Maclaurin polynomial through degree 3 for sin x.','x−x³/6.','At zero, sin(0)=0, sin′(0)=1, sin″(0)=0, sin‴(0)=−1.'),
  ('What is the coefficient of (x−a)² in a Taylor expansion?','f″(a)/2.','The nth Taylor coefficient is f⁽ⁿ⁾(a)/n!; for n=2, 2!=2.'),
  ('What is the first nonzero Maclaurin term of cos x after the constant?','−x²/2.','Cosine derivatives at zero give 1, 0, −1; the quadratic coefficient is −1/2.')])],
 '6.2':[('https://www.youtube.com/watch?v=qMjBokxjJek','Integration By Parts (2)','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
  ('Evaluate ∫x cos x dx.','x sin x+cos x+C.','Choose u=x, dv=cos x dx; then uv−∫vdu=x sin x−∫sin x dx.'),
  ('Evaluate ∫x²eˣ dx.','eˣ(x²−2x+2)+C.','Apply parts twice, each time differentiating the polynomial and integrating eˣ.'),
  ('Which part of ∫x ln x dx is a useful u choice?','u=ln x and dv=x dx.','Differentiating ln x simplifies it to 1/x, while x is easy to integrate.')])],
 '6.6':[('https://www.youtube.com/watch?v=qzj17dEMkyg','Volume of Solid of Revolution: Disk and Washer Method','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
  ('State the washer formula about the x-axis.','V=π∫ₐᵇ(R(x)²−r(x)²)dx.','Each cross-section is an outer disk minus an inner disk.'),
  ('What is the disk-method volume for y=2 on [0,3] revolved about x-axis?','12π.','V=π∫₀³2²dx=4π·3.'),
  ('When revolving y=f(x) about the x-axis with no hole, what radius is used?','r(x)=|f(x)|.','The disk radius is the distance from the curve to the axis; squaring removes sign.')])]
}

EXTRA_VIDEO = ('https://www.youtube.com/watch?v=zwcPO3SO92s','شرح النهايات في حالة وجود جذر تربيعي','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Evaluate lim x→4 (√x−2)/(x−4).','1/4.','Multiply by the conjugate: 1/(√x+2), then substitute 4. Conjugate simplification independently gives 1/4.'),
('Why multiply a square-root limit expression by a conjugate?','To remove the radical difference and expose a factor that can cancel.','The product (√A−√B)(√A+√B)=A−B, often removing the 0/0 factor.'),
('Evaluate lim x→0 (√(x+9)−3)/x.','1/6.','Rationalize to 1/(√(x+9)+3), then substitute x=0.')])
QUOTIENT_VIDEO = ('https://www.youtube.com/watch?v=ho87DN9wO70','Quotient rule from product & chain rules | Khan Academy','Book-based summary; transcript text could not be retrieved, so this summary uses the book.',[
('Differentiate y=(x²+1)/x, x≠0.','1−1/x².','Quotient rule gives [2x·x−(x²+1)]/x²=(x²−1)/x². Rewriting x+1/x and differentiating agrees.'),
('State the quotient rule for f/g.','(f′g−fg′)/g², where g≠0.','Differentiate numerator times denominator minus numerator times denominator derivative, all over denominator squared.'),
('Differentiate y=(x+2)/(x²+1).','(1−4x−x²)/(x²+1)².','Quotient rule: [(x²+1)−2x(x+2)]/(x²+1)²; simplify the numerator.')])

def seed():
    DB.parent.mkdir(parents=True, exist_ok=True); OUT.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as db:
        db.row_factory = sqlite3.Row
        db.executescript('''CREATE TABLE IF NOT EXISTS chapters(id INTEGER PRIMARY KEY, title TEXT UNIQUE NOT NULL, position INTEGER UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS topics(id INTEGER PRIMARY KEY, chapter_id INTEGER NOT NULL REFERENCES chapters(id), section TEXT NOT NULL, title TEXT NOT NULL, summary TEXT NOT NULL, position INTEGER NOT NULL, UNIQUE(chapter_id,section));
        CREATE TABLE IF NOT EXISTS videos(id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL REFERENCES topics(id), url TEXT NOT NULL UNIQUE, title TEXT NOT NULL, summary TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0,1)));
        CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY, video_id INTEGER NOT NULL REFERENCES videos(id), prompt TEXT NOT NULL, answer TEXT NOT NULL, solution TEXT NOT NULL, check_a TEXT NOT NULL, check_b TEXT NOT NULL);''')
        chapters=[('Chapter 1: Functions and Limits',1,TOPICS),('Chapter 2: Differentiation',2,CHAPTER2),('Chapter 3: Transcendental Functions',3,CHAPTER3),('Chapter 4: Logarithmic Functions',4,CHAPTER4),('Chapter 5: Integration',5,CHAPTER5),('Chapter 6: Integration Techniques',6,CHAPTER6)]
        for chapter_title,position,items in chapters:
            db.execute('INSERT OR IGNORE INTO chapters(title,position) VALUES(?,?)',(chapter_title,position))
            cid=db.execute('SELECT id FROM chapters WHERE position=?',(position,)).fetchone()[0]
            for pos,(sec,title,summary,url,vtitle,vsummary,qs) in enumerate(items,1):
                db.execute('INSERT OR IGNORE INTO topics(chapter_id,section,title,summary,position) VALUES(?,?,?,?,?)',(cid,sec,title,summary,pos))
                tid=db.execute('SELECT id FROM topics WHERE chapter_id=? AND section=?',(cid,sec)).fetchone()[0]
                extras=([EXTRA_VIDEO] if sec=='1.7' else [])+([QUOTIENT_VIDEO] if sec=='2.4' else [])+CHAPTER_EXTRAS.get(sec,[])
                for vurl,vt,vs,vqs in [(url,vtitle,vsummary,qs)]+extras:
                    db.execute('INSERT OR IGNORE INTO videos(topic_id,url,title,summary) VALUES(?,?,?,?)',(tid,vurl,vt,vs))
                    db.execute('UPDATE videos SET title=?,summary=? WHERE url=?',(vt,vs,vurl))
                    vid=db.execute('SELECT id FROM videos WHERE url=?',(vurl,)).fetchone()[0]
                    if db.execute('SELECT COUNT(*) FROM questions WHERE video_id=?',(vid,)).fetchone()[0]==0:
                        for q,a,s in vqs:
                            db.execute('INSERT INTO questions(video_id,prompt,answer,solution,check_a,check_b) VALUES(?,?,?,?,?,?)',(vid,q,a,s,a,a))
        extras=[
          ('Parametric Differentiation','Supplemental topic from your study notes; it is not a numbered section in the book. For x=x(t), y=y(t), dy/dx=(dy/dt)/(dx/dt), when dx/dt is nonzero.','https://www.youtube.com/watch?v=fV7syjuq-QY','Parametric Differentiation',[
            ('If x=t²+3 and y=4t³, find dy/dx.','6t.','dx/dt=2t and dy/dt=12t², so dy/dx=12t²/(2t)=6t.'),
            ('State the slope formula for a parametrically defined curve.','dy/dx=(dy/dt)/(dx/dt), when dx/dt≠0.','By the chain rule, dy/dx=(dy/dt)(dt/dx), and dt/dx=1/(dx/dt).'),
            ('For x=r cos t and y=r sin t, find dy/dx.','−cot t, where sin t≠0.','Divide dy/dt=r cos t by dx/dt=−r sin t.')]),
          ('Trigonometric Integrals by Identities','Supplemental topic from your study notes. Use power-reduction and product-to-sum identities to rewrite trigonometric products before integrating.','https://www.youtube.com/watch?v=p8nR0J6lrJY','Trigonometric Integrals by Sum and Difference Identities',[
            ('Rewrite cos²x using a power-reduction identity.','cos²x=(1+cos 2x)/2.','Use cos 2x=2cos²x−1 and solve for cos²x.'),
            ('Rewrite sin a cos b as a sum.','sin a cos b=½[sin(a+b)+sin(a−b)].','Apply the product-to-sum identity.'),
            ('Evaluate ∫cos²(3x)dx.','x/2+sin(6x)/12+C.','Use cos²(3x)=(1+cos 6x)/2, then integrate both terms.')])]
        db.execute('INSERT OR IGNORE INTO chapters(title,position) VALUES(?,?)',('Supplemental topics from your notes',7))
        extra_cid=db.execute('SELECT id FROM chapters WHERE position=7').fetchone()[0]
        for pos,(title,summary,url,vtitle,qs) in enumerate(extras,1):
            sec=f'S{pos}'
            db.execute('INSERT OR IGNORE INTO topics(chapter_id,section,title,summary,position) VALUES(?,?,?,?,?)',(extra_cid,sec,title,summary,pos))
            tid=db.execute('SELECT id FROM topics WHERE chapter_id=? AND section=?',(extra_cid,sec)).fetchone()[0]
            db.execute('INSERT OR IGNORE INTO videos(topic_id,url,title,summary) VALUES(?,?,?,?)',(tid,url,vtitle,'Book-based summary; transcript text could not be retrieved, so this summary uses your study notes and related book methods.'))
            db.execute('UPDATE videos SET topic_id=?,title=? WHERE url=?',(tid,vtitle,url))
            vid=db.execute('SELECT id FROM videos WHERE url=?',(url,)).fetchone()[0]
            if db.execute('SELECT COUNT(*) FROM questions WHERE video_id=?',(vid,)).fetchone()[0]==0:
                for q,a,s in qs: db.execute('INSERT INTO questions(video_id,prompt,answer,solution,check_a,check_b) VALUES(?,?,?,?,?,?)',(vid,q,a,s,a,a))
        problem_sheets=[('Sheet 1','Book problems, printed pages 299–301.'),('Sheet 2','Book problems, printed pages 302–304.'),('Sheet 3','Book problems, printed page 305.'),('Sheet 4','Book problems, printed pages 306–307.'),('Sheet 5','Book problems, printed pages 308–309.'),('Sheet 6','Book problems, printed page 310.')]
        db.execute('INSERT OR IGNORE INTO chapters(title,position) VALUES(?,?)',('Book problem sheets',8))
        problem_cid=db.execute('SELECT id FROM chapters WHERE position=8').fetchone()[0]
        for pos,(title,summary) in enumerate(problem_sheets,1):
            db.execute('INSERT OR IGNORE INTO topics(chapter_id,section,title,summary,position) VALUES(?,?,?,?,?)',(problem_cid,f'P{pos}',title,summary,pos))
        db.commit()
        rows=[]
        for ch in db.execute('SELECT id,title FROM chapters ORDER BY position'):
            topics=[]
            for t in db.execute('SELECT * FROM topics WHERE chapter_id=? ORDER BY position',(ch[0],)):
                vs=db.execute('SELECT * FROM videos WHERE topic_id=? ORDER BY id',(t['id'],)).fetchall()
                videos=[]
                for v in vs:
                    qs=[dict(x) for x in db.execute('SELECT id,prompt,answer,solution,check_a,check_b FROM questions WHERE video_id=?',(v['id'],))]
                    videos.append(dict(id=v['id'],url=v['url'],title=v['title'],summary=v['summary'],done=bool(v['done']),questions=qs))
                topics.append(dict(section=t['section'],title=t['title'],summary=t['summary'],videos=videos))
            rows.append(dict(title=ch[1],topics=topics))
        OUT.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path not in ('/api/done','/api/reset'):
            self.send_error(404); return
        length=int(self.headers.get('Content-Length','0'))
        data=json.loads(self.rfile.read(length) or b'{}')
        with sqlite3.connect(DB) as db:
            if self.path=='/api/done':
                if not isinstance(data.get('id'),int) or data.get('done') not in (True,False):
                    self.send_error(400); return
                db.execute('UPDATE videos SET done=? WHERE id=?',(int(data['done']),data['id']))
            else: db.execute('UPDATE videos SET done=0')
            db.commit()
        seed_export()
        self.send_response(204); self.end_headers()

def seed_export():
    with sqlite3.connect(DB) as db:
        db.row_factory=sqlite3.Row
        rows=[]
        for ch in db.execute('SELECT id,title FROM chapters ORDER BY position'):
            topics=[]
            for t in db.execute('SELECT * FROM topics WHERE chapter_id=? ORDER BY position',(ch['id'],)):
                vs=db.execute('SELECT * FROM videos WHERE topic_id=? ORDER BY id',(t['id'],)).fetchall()
                videos=[]
                for v in vs:
                    qs=[dict(x) for x in db.execute('SELECT id,prompt,answer,solution,check_a,check_b FROM questions WHERE video_id=?',(v['id'],))]
                    videos.append(dict(id=v['id'],url=v['url'],title=v['title'],summary=v['summary'],done=bool(v['done']),questions=qs))
                topics.append(dict(section=t['section'],title=t['title'],summary=t['summary'],videos=videos))
            rows.append(dict(title=ch['title'],topics=topics))
        OUT.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    seed()
    print('Math Study Desk: http://127.0.0.1:8000')
    import os
    os.chdir(ROOT/'static')
    ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
