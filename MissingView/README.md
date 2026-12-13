# Mathematical construction and original experiment

[Overview](../README.md) · [Follow-up experiments](../EXPERIMENTS.md) · [Reference data](results.json)

**Can two worlds agree on five observations and still need different numbers of dimensions?**

Start with [the six landmarks](landmarks.csv). In the first five rows, compare the last four columns. In the sixth row, compare the two y values. A single turn history, LL, separates the two possibilities.

## Run the experiment

Run from this folder with Python 3.10 or later. The proofs use only the standard library. Use normal Python so that assertions are enabled.

```sh
python3 certify.py
python3 pixel_proof.py
```

For the numerical experiments, install NumPy in your Python environment. The reference run used NumPy 2.3.5. The next commands regenerate the included data files.

```sh
python3 -m pip install numpy
python3 test.py
python3 forecast.py
```

- `worlds.py` creates the two trees, the test cameras, the hidden coordinate and the control scenes.
- `infer.py` contains the estimators. The affine stage accepts only matched rows, landmark indices and landmark coordinates. The second stage also knows the tree order and a family of possible rules.
- `test.py` regenerates `results.json`, `trials.csv` and `landmarks.csv`. Seed 20261213 controls the permutation and random scenes. Tiny floating point differences can occur across machines.
- `forecast.py` regenerates `forecast.json` for the 15-point experiment, including the equal landmark budget comparison at pixel resolution.

### Optional artwork

To render both cover drawings on a Linux system with a C++17 compiler, install Pillow and compile the included rasterizer. The proofs and numerical experiments work without either of these steps.

```sh
python3 -m pip install "Pillow>=9.1"
c++ -std=c++17 -O3 -fPIC -shared stroke.cpp -o stroke.so
python3 render.py
```

This writes `four.png` and `five.png` in the working directory. To try a different camera, run `python3 render.py --x 125 --y 110 --shift -0.18`. Each run replaces the two images. The renderer joins corresponding fractions of the arcs and interpolates z with 3t² − 2t³ along each edge. It frames each drawing separately. The experiment scores endpoints only. The film illustrates the experiment with zooms and transitions. To rebuild the [animated comparison](../media/two-worlds.gif), run `python3 preview.py` after compiling the same rasterizer. The script uses DejaVu Sans Bold by default. Set the `PREVIEW_FONT` environment variable to the path of another bold TrueType font if necessary. It draws both cameras directly from the arcs, uses a common scale, and aligns the two origins on the frame that marks the five anchors and LL. The movie and PDF are provided as finished media.

## How the worlds are made

At the root both drawings start at (0,0), heading up with unit mass. A point's name is its list of left and right turns. The full binary tree through depth 17 contains 262,143 nodes including the root. The same name identifies a match in each view.

For either possible next turn, attach it to the history to form a word w. First Turn scores the length of its longest palindromic suffix. Déjà Vu scores one plus the longest suffix found in w with its final symbol removed, allowing overlap. Let a be the chosen score, b its sibling's score and m the incoming mass. Draw a circular arc tangent to the incoming direction, with radius √(ma/b) and signed turn angle ±arccos(√(a/(a+b))). Left is positive. Pass on mass ma/(a+b).

The four coordinates of a node are X = (Fₓ,Fᵧ,Dₓ,Dᵧ). The first two cameras read the two coordinate pairs. The new camera mixes Fₓ and Dₓ with coefficients cos(118°) and sin(118°). It mixes Fᵧ and Dᵧ with cos(121°) and sin(121°), then translates the pair by (0.22, −0.13). The angles were chosen for visual clarity. This first example is an affine positive control by construction.

The adversarial world adds one coordinate. For each j from 2 to the length of the history, add 0.72^(j−2) to z if turn j repeats turn j−1. Otherwise add zero. The third camera now subtracts 0.32z from its vertical output. The first two cameras ignore z.

## Why one extra point works

Subtract the root row. The four rows L, R, LRL and RLR have a nonzero four-by-four determinant, checked by rational enclosures in `certify.py`. Thus the two original images span four affine directions. In any four-dimensional affine explanation the map to the first two views combined must be invertible. The third camera must therefore be an affine function of X. Its coefficients are uniquely fixed by the five landmarks including the root.

All five landmarks have z = 0. Every alternating history also has z = 0, however long. At LL, z = 1. The unique prediction for the third y coordinate is about 0.207202. The second world gives −0.112798. This separation is exactly 0.32 in the construction. The determinant of the five directions (X,z) equals the earlier four-by-four determinant by expansion in the last column. The measured third y includes a nonzero multiple of z, so the three views need at least five affine directions. The construction supplies five, establishing equality.

This exact result concerns the ideal generator. The [precision audit](../review/Findings.md#three-meanings-of-dimension) separately bounds the minimum dimension of the 15 printed observations with and without tolerance.

## What was learned

The first stage shuffles node order consistently across views. It receives five landmarks and the two full matched images. The second stage receives the tree order and the first 15 third-view positions, through depth three. It starts from the five-landmark affine prediction and computes residual changes from parent to child. Four possible two-turn endings are allowed separate offsets. A shared geometric multiplier is assumed across levels. Neither those offsets nor the multiplier are given to the estimator.

There are four edges at depth two. The eight at depth three provide two instances of each ending. A one-parameter least squares fit compares their residual changes to the depth-two pattern. The recovered vertical offsets are (−0.32, 0, 0, −0.32) in LL, LR, RL, RR order. The multiplier is 0.72. With unrounded coordinates, all 262,128 withheld positions are within 10⁻¹² drawing units. Deeper levels follow the same planted law. Many other laws could fit the first 15 examples and diverge later.

For the pixel test each coordinate is rounded after the fixed map x ↦ 512 + 150x. The affine comparison refits on all 15 training rows. The pair model uses five rows for its base plus all 15 for the correction. On the same withheld rows, root mean squared Euclidean error is 93.20 pixels versus 5.22. The learned multiplier is about 0.708. These results depend on the chosen anchors, scaling, camera and model family.

## Why the camera matters

An affine measurement table with one row per point and two columns per view has centered rank at most d if all cameras act on the same d-dimensional points. Conversely, a rank factorization gives such an explanation for unrestricted affine cameras. The rank is a minimum under these assumptions. It does not give an upper bound on hidden directions that all cameras ignore.

With coordinate errors bounded by e, the change in the centered table has operator norm at most e times the square root of the number of entries. This follows from the Frobenius norm bound and the fact that centering is an orthogonal projection. Counting singular values above this budget gives a conservative lower bound, with a floating point tolerance in the code. Rank controls use a separate 90% fit per view before rounding. The 700 random trials used five views, 512 Gaussian points per trial and dimensions two through eight. Their success is specific to this setup. Hiding a coordinate in every view returns only four for all 100 five-dimensional controls.

Perspective divides by depth. In 100 unrounded synthetic 3D pinhole scenes the affine test always returned four. Each passed the following necessary condition for perspective.

For any pair of ideal projective cameras on a single static 3D scene there must be a common nonzero matrix G such that pᵀGq = 0, with p = (x,y,1) and q = (u,v,1) as column vectors. Distinct camera centers give the familiar fundamental matrix constraint up to transpose. For coincident centers q is proportional to Hp for an invertible H. Then G = HᵀS works for any nonzero skew-symmetric S, since (Hp)ᵀS(Hp) vanishes.

Stacking the nine products (xu, xv, x, yu, yv, y, u, v, 1) gives one linear equation per match. Full column rank nine precludes a nonzero solution. Lower rank alone cannot establish a physical reconstruction. Shuffling correspondences in a genuine 3D control triggered a false rejection, illustrating why matching is essential.

- `certify.py` uses the root and eight other early matches. It encloses each square root using integer arithmetic and propagates rational intervals through the determinant. Its absolute value lies between 0.000003184 and 0.000003185.
- `pixel_proof.py` uses a different set of nine widely spread matches selected by pivoted QR on the transposed rounded product table. It rechecks their rounded coordinates from the turn rules. Coordinates are in pixels relative to the center, positive y up, at 150 pixels per unit.
- For a product a·b with component errors bounded by e₁ and e₂, the error is bounded by |a|e₂ + |b|e₁ + e₁e₂. Apply this to every entry of the product matrix M. With independent ±3 pixels around every rounded coordinate, the maximum absolute row sum of E M⁻¹ is bounded by 0.933 for the perturbation E. The code uses exact fractions. Since this is less than one, I + E M⁻¹ is invertible, so M + E is invertible for every such perturbation.

The results concern matched point positions. Silhouettes, moving objects, lens distortion, wrong matches and arbitrary nonlinear observation maps are different problems. One symbolic address determines all the coordinates. Affine dimension need not equal the number of underlying causes, independent parameters of a generator, or physical spatial dimensions.

## Background

- [Tomasi and Kanade, Shape and Motion from Image Streams under Orthography, 1992](https://cs.brown.edu/courses/cs143/2011/proj5/Tomasi_Kanade_IJCV_1992.pdf)
- [Hartley and Zisserman, Multiple View Geometry, chapter 9](https://www.robots.ox.ac.uk/~vgg/hzbook/hzbook2/HZepipolar.pdf)

These references cover the general methods. The tree experiments, camera choices and numerical results are specified in this package.
