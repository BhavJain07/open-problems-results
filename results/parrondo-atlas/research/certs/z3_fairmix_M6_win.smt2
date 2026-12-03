; benchmark generated from python API
(set-info :status unknown)
(declare-fun p1 () Real)
(declare-fun p2 () Real)
(declare-fun g () Real)
(assert
 (> p1 0.0))
(assert
 (< p1 1.0))
(assert
 (> p2 0.0))
(assert
 (< p2 1.0))
(assert
 (> g 0.0))
(assert
 (< g 1.0))
(assert
 (let ((?x65 (* p1 (^ p2 5.0))))
 (= ?x65 (* (- 1.0 p1) (^ (- 1.0 p2) 5.0)))))
(assert
 (< p1 (/ 1.0 2.0)))
(assert
 (let ((?x174 (* (- 1.0 (+ (/ g 2.0) (* (- 1.0 g) p1))) (^ (- 1.0 (+ (/ g 2.0) (* (- 1.0 g) p2))) 5.0))))
(let ((?x9 (/ g 2.0)))
(let ((?x13 (+ ?x9 (* (- 1.0 g) p1))))
(let ((?x173 (- (* ?x13 (^ (+ ?x9 (* (- 1.0 g) p2)) 5.0)) ?x174)))
(<= ?x173 0.0))))))
(check-sat)
