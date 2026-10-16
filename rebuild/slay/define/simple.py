"""slay.define.simple -- GD-Simple: an elastic pipe body over an offset shroud.

WHAT IT IS. A bounded length of pipe carrying the PIPELINE'S OWN SECTION --
same OD, same wall -- whose only departures from plain pipe are that its
elastic modulus is a free parameter and that it never yields. An offset
shroud sits underneath it and takes the roller contact. Both halves are
free: the body's length and modulus, and the shroud's V, L1 and L2.

    s increasing ->  vessel                         catenary
                        |         Xb (body)        |
          ==============|==========================|==============
          plain pipe    |   pipe body, E free,     |   plain pipe
          J2, 210 GPa   |   fully elastic          |   J2, 210 GPa
                        |__________________________|
                              |                |
                              |  GD-SH below   |   V measured pipe C/L
                              |________________|   down to the BOTTOM FLAT

WHY IT IS A COMPOSITE AND NOT A NEW COMPONENT CODE. There is no `GD-Simple`
class and there must not be one here. `component_spec.py`, `ils_builder.py`
AND `fixtures/standard_ils_layouts.json` are all MIRRORED from
Slay-ILS-Designer-V1.0 and hashed in `fixtures/mirror_provenance.json`
(G7) -- a new component class, a new builder branch and a new archetype in
the fixture are each a guardrail violation caught by
`test_config_ownership.py`. So GD-Simple is assembled HERE, out of two
codes the mirror already has, and handed to the mirrored builder. The
builder stays the single author of what a component IS; this module only
says which components there are and how big.

THE PIPE BODY IS A NEUTRAL GD-TP, and that is a documented capability
rather than a trick. `ThickPipeBody.validate` was relaxed from `>` to `>=`
on 5 Sep 2026 precisely to allow it: "EQUAL is now legal and means a
NEUTRAL section: OD_comp == OD_pipe, V == 0, wt_ratio == 1. The component
is geometrically indistinguishable from the header pipe but is still a
distinct artifact that owns the section over its span." Owning the span is
the whole point -- it is what gives the body an `owner` tag for the
modulus override and an extent for the Xb/Xe regions.

WHAT THIS MODULE DOES *NOT* DO, because it cannot at this layer:

  * It does not apply E. A modulus is resolved per element in
    `slay.physics.sections`, four layers up. `Simple.E_by_owner` is the
    hand-off: a dict this module can build and that layer can consume.
  * It does not make the body elastic. The constitutive law is chosen in
    `slay.solve.kernel` from `Problem.elastic_spans`, which are ARC spans
    and so need an `s_centre` this layer has never heard of.
    `Simple.body_span(s_centre)` computes one on demand.

Both are deliberate: this layer owns the ILS-local frame and nothing else.

Workflow: none -- pure transforms.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path

import config
import ils_builder

# The composite's name. It is NOT a `code` -- no component carries it --
# and nothing in the mirror will recognise it. It names the ASSEMBLY.
ARCHETYPE_ID = 'ILS-SIMPLE'

# `id` fields for the two bodies. These become the element `owner` tags, so
# they are what the modulus override and the region scheme key on, and
# renaming one silently unhooks both.
BODY_ID = 'BODY'
SHROUD_ID = 'SH'

_FIXTURE = (Path(__file__).resolve().parents[2]
            / 'fixtures' / 'standard_ils_layouts.json')


class SimpleRuleError(ValueError):
    """A GD-Simple that is not what GD-Simple means."""


@dataclass(frozen=True)
class Simple:
    """A built GD-Simple, and the two facts the ILS cannot carry.

    `ils` is an ordinary `ils_builder` product and every existing consumer
    takes it unchanged. `E` and the body extent ride alongside because the
    mirrored component model has nowhere to put a per-component modulus and
    nowhere to say "this span does not yield".
    """
    ils: object
    E: float                 # None on a SHROUD-ONLY GD-Simple: there is no
                             # body to give a modulus to.
    L_body: float            # 0.0 on a shroud-only GD-Simple.
    V: float = None          # None on a body-only GD-Simple: no shroud,
    L1: float = None         # because the thing it stands in for changes
    L2: float = None         # nothing a roller touches (EA-ST).
    centre_x: float = 0.0

    @property
    def has_shroud(self) -> bool:
        return self.V is not None

    @property
    def has_body(self) -> bool:
        """False on a SHROUD-ONLY GD-Simple -- the lift without the
        stiffening.

        It is the baseline the design had no row for: an ILS does two things
        at once, holding the pipe off the roller and stiffening it, and
        every other GD-Simple delivers both together. With no body the pipe
        is ordinary J2 line pipe from end to end and the shroud alone takes
        the contact, so whatever such a case shows is the LIFT, attributable
        to nothing else.

        It is coherent because the shroud was never tied to the body: its
        association is to `pipeline_centreline` (see `spec`), so removing
        the body leaves the shroud fully constrained.
        """
        return self.L_body > 0.0

    @property
    def extent(self) -> tuple[float, float]:
        """The ASSEMBLY's extent -- the longer of body and shroud."""
        return self.ils.extent

    @property
    def body_extent(self) -> tuple[float, float]:
        """The BODY's extent in ILS-LOCAL x. Not the assembly's: the shroud
        is independently sized and either one may be the longer.

        RAISES on a shroud-only GD-Simple rather than returning the
        zero-length span `(centre_x, centre_x)`. A zero-length span matches
        no element, so it would pass silently into `elastic_spans` and leave
        the caller believing a body had been made elastic when there is no
        body at all.
        """
        if not self.has_body:
            raise SimpleRuleError(
                'GD-Simple: this is a SHROUD-ONLY component (L_body = 0) '
                'and has no body extent. Guard with `has_body`.')
        return (self.centre_x - self.L_body / 2.0,
                self.centre_x + self.L_body / 2.0)

    def body_span(self, s_centre: float) -> tuple[float, float]:
        """The body's span in MATERIAL arc coordinates, (lo, hi).

        `s = s_centre - x_local`, so the local extent reverses: the
        catenary-side end of the body is the HIGHER s. Returned lo-first
        because that is what `elastic_spans` and `Problem` expect, and a
        reversed span silently matches no element at all rather than
        failing.
        """
        xl, xh = self.body_extent
        return (s_centre - xh, s_centre - xl)

    def E_by_owner(self) -> dict:
        """What `slay.physics.sections.bind_sections` needs to give the body
        its own modulus. The pipeline either side is untouched.
        """
        if not self.has_body:
            return {}
        return {BODY_ID: self.E}

    def elastic_spans(self, s_centre: float) -> tuple:
        """The body's span, as the one-element tuple `build_problem` takes.

        ADD this to whatever spans the caller already has -- do NOT pass it
        alone. The sweep forces its feedstock buffer elastic through the
        same argument, and replacing that span lets the buffer yield and
        carry a plastic hinge forward into every later position (L109).

        EMPTY on a shroud-only GD-Simple, and that is the right answer
        rather than an omission: with no body there is no span that must not
        yield, and the pipe under the shroud is ordinary J2 line pipe like
        the pipe either side of it.
        """
        if not self.has_body:
            return ()
        return (self.body_span(s_centre),)


def _base_pipeline() -> dict:
    """The pipeline the composite is built on.

    Read from the fixture's own ILS-SHTP entry rather than written out here,
    so GD-Simple is on the same 406.4 x 21 line pipe as every validated
    case and does not acquire a second source of truth for it.
    """
    arch = {a['id']: a for a in
            json.loads(_FIXTURE.read_text())['archetypes']}
    return copy.deepcopy(arch['ILS-SHTP']['definition']['pipeline'])


def spec(*, E: float, L_body: float, V: float = None, L1: float = None,
         L2: float = None, centre_x: float = 0.0, OD: float = None,
         t_wall: float = None) -> dict:
    """The `ils_builder` spec for one GD-Simple. Validated, not trusted.

    `E` is in Pa. Every length is in METRES -- this layer does not know what
    a diameter is, and a caller working in D converts before calling.

    `centre_x` moves BOTH bodies together, because GD-Simple is one
    component: the body sits on the shroud and they share a centre. Their
    LENGTHS are independent (`L_body` against `L1`/`L2`); their positions
    are not, and offering a second centre would invite a GD-Simple whose
    body hangs off the end of its own shroud.
    """
    # NO SHROUD IS A LEGITIMATE GD-SIMPLE, and it is what an EA-ST reduces
    # to. A top structure sits ON the pipe and changes nothing a roller
    # touches -- measured, not assumed: `contact_at` returns the plain pipe
    # 0.2032 m with owner 'pipe' at every station of an ILS-EAST. There is
    # no lift to reproduce, and a shroud put there anyway would need
    # V = OD/2 for zero lift, which is a component doing nothing while still
    # owning contact.
    #
    # ALL THREE OR NONE. A shroud needs V, L1 and L2 together; two of the
    # three is a half-stated component, and defaulting the third would
    # invent geometry the caller did not ask for.
    shroud = (V, L1, L2)
    if any(v is not None for v in shroud) and any(v is None for v in shroud):
        raise SimpleRuleError(
            f'GD-Simple: a shroud needs V, L1 and L2 together, got '
            f'V={V!r}, L1={L1!r}, L2={L2!r}. Pass all three for a body on a '
            f'shroud, or none for a body alone.')
    has_shroud = V is not None

    pipe = _base_pipeline()
    if OD is not None:
        pipe['OD_pipe'] = float(OD)
    if t_wall is not None:
        pipe['t_pipe'] = float(t_wall)
    t_pipe = float(pipe['t_pipe'])
    OD_pipe = float(pipe['OD_pipe'])

    # L_body = 0 IS THE SHROUD-ONLY BASELINE, ruled 16 Oct 2026 (item 42):
    # the lift with no stiffening. It is legal only WITH a shroud -- a
    # GD-Simple with neither body nor shroud is not a component, it is plain
    # pipe, and plain pipe is run by not building an ILS at all.
    has_body = L_body > 0.0
    if not has_body:
        if L_body < 0.0:
            raise SimpleRuleError(
                f'GD-Simple: L_body cannot be negative, got {L_body!r}')
        if not has_shroud:
            raise SimpleRuleError(
                'GD-Simple: L_body = 0 means SHROUD-ONLY and needs a shroud '
                '-- pass V, L1 and L2. With neither body nor shroud there is '
                'no component at all; run plain pipe by building no ILS.')
    elif not E > 0.0:
        raise SimpleRuleError(
            f'GD-Simple: E must be positive, got {E!r}. E is the whole '
            'reason this component exists; there is no default for it.')
    if has_shroud and min(L1, L2, V) <= 0.0:
        raise SimpleRuleError(
            f'GD-Simple: L1, L2 and V must all be positive -- got '
            f'L1={L1!r}, L2={L2!r}, V={V!r}')
    # The shroud's own floor, restated here so the message names GD-Simple
    # rather than GD-SH. `OffsetShroud.validate` would catch it too.
    if has_shroud and V < OD_pipe / 2.0:
        raise SimpleRuleError(
            f'GD-Simple: V ({V * 1000:.1f} mm) is measured from the pipe '
            f'CENTRELINE down to the shroud BOTTOM FLAT, so it cannot be '
            f'less than the pipe radius ({OD_pipe / 2 * 1000:.1f} mm) -- '
            'the shroud would sit inside the pipe.')

    return {
        'schema_version': 1,
        'ils': {'name': ARCHETYPE_ID, 'frame': 'local',
                # LOWEST, not STRICT. Body and shroud both claim contact
                # wherever they overlap, and under STRICT the assembly
                # refuses to build. LOWEST is right because the shroud is
                # genuinely the deeper of the two everywhere the body is
                # neutral -- V >= OD/2 is what guarantees it, and that is
                # checked above rather than assumed here.
                'ownership': 'lowest'},
        'pipeline': dict(pipe, provenance='PAPER'),
        # Pinned for the same reason ILS-SHTP pins it: assembly mass
        # includes header steel, so a header that moves with a builder
        # default moves every recorded mass with it.
        'header': {'half_length': 6.0, 'provenance': 'DERIVED'},
        'components': ([
            {'code': 'GD-SH', 'id': SHROUD_ID, 'centre_x': float(centre_x),
             'V': float(V), 'L1': float(L1), 'L2': float(L2),
             # DESIGN, not PAPER: no published study defines a GD-Simple.
             # The PIPELINE above stays PAPER -- it is the same 406.4 x 21
             # line pipe every validated case runs on.
             'provenance': 'DESIGN'}] if has_shroud else []) + ([
            # THE NEUTRAL BODY. t_comp == t_pipe exactly, which is what
            # makes OD_comp == OD_pipe and the stiffness step vanish. It is
            # NOT a thick pipe with a small wall: there is no step at all,
            # and `report.junction` will find no junction to probe, which
            # is why GD-Simple needs the Xb/Xe scheme.
            #
            # ABSENT on the shroud-only baseline, which is the whole point
            # of it: no body means no elastic span and no modulus override,
            # so the pipe is ordinary J2 from end to end.
            {'code': 'GD-TP', 'id': BODY_ID, 'centre_x': float(centre_x),
             't_comp': t_pipe, 'L_comp': float(L_body),
             'provenance': 'DESIGN'},
        ] if has_body else []),
        # The association ties the SHROUD to the centreline, so a body-only
        # GD-Simple has none to declare.
        'associations': ([
            {'type': 'PositionOrientation',
             'from': {'component': SHROUD_ID},
             'to': {'datum': 'pipeline_centreline'},
             'constraint': 'V', 'value': float(V)},
        ] if has_shroud else []),
    }


def build(*, E: float = None, L_body: float, V: float = None,
          L1: float = None, L2: float = None,
          centre_x: float = 0.0, OD: float = None,
          t_wall: float = None) -> Simple:
    """Build one GD-Simple. `E` defaults to the pipeline steel's.

    Defaulting E to `config.STEEL_E` is not a licence to leave it unsaid --
    it is the one value that makes GD-Simple a CONTROL case, identical to
    plain pipe in stiffness and differing only in that it cannot yield. Any
    other modulus has to be stated.

    `L_body = 0` with a shroud is the SHROUD-ONLY baseline: the lift with no
    stiffening, pipe that is ordinary J2 from end to end. Pass no `E` with
    it. See `Simple.has_body` for why it is worth having.
    """
    # A NEGATIVE BODY IS CHECKED FIRST, before the shroud-only branch below
    # treats "not positive" as "absent". Without this, build(L_body=-1, E=...)
    # reports that a shroud-only component has no body to give a modulus to
    # -- true of what it decided the caller meant, and useless to a caller
    # who typed a minus sign. `spec` repeats the check for its own callers.
    if L_body < 0.0:
        raise SimpleRuleError(
            f'GD-Simple: L_body cannot be negative, got {L_body!r}')
    has_body = L_body > 0.0
    # E IS MEANINGLESS WITHOUT A BODY and is refused rather than ignored: a
    # caller who passes one has misunderstood what a shroud-only case is,
    # and silently dropping it would leave them expecting an elastic span
    # that was never created.
    if not has_body:
        if E is not None:
            raise SimpleRuleError(
                f'GD-Simple: L_body = 0 is SHROUD-ONLY and has no body to '
                f'give a modulus to, but E={E!r} was passed. Omit E.')
    else:
        E = config.STEEL_E if E is None else float(E)
    sp = spec(E=E, L_body=L_body, V=V, L1=L1, L2=L2, centre_x=centre_x,
              OD=OD, t_wall=t_wall)
    ils = ils_builder.build_ils(sp)

    # THE BODY MUST HAVE COME OUT NEUTRAL. Asserted against the BUILT
    # assembly, not against the spec we sent: the point of G7 is that
    # `ils_builder` is the author of what a component is, so the only
    # trustworthy answer comes from asking it afterwards. On the shroud-only
    # baseline the same reasoning says the opposite thing -- the builder
    # must have made NO body -- and it is asserted just as explicitly,
    # because a body appearing from a default would make the baseline a
    # quiet duplicate of an ordinary case.
    body = [c for c in ils.assembly.components
            if getattr(c, 'code', None) == 'GD-TP']
    want = 1 if has_body else 0
    if len(body) != want:
        raise SimpleRuleError(
            f'GD-Simple: expected exactly {want} GD-TP body, built '
            f'{len(body)}')
    if has_body:
        b = body[0]
        if abs(b.OD_comp - ils.assembly.pipe.OD_pipe) > 1.0e-12:
            raise SimpleRuleError(
                f'GD-Simple: the body is not neutral -- OD_comp '
                f'{b.OD_comp * 1000:.3f} mm against pipe OD '
                f'{ils.assembly.pipe.OD_pipe * 1000:.3f} mm. GD-Simple '
                'carries the PIPELINE section; a stepped one is a GD-TP '
                'study.')
    _f = lambda v: None if v is None else float(v)      # noqa: E731
    return Simple(ils=ils, E=_f(E), L_body=float(L_body), V=_f(V),
                  L1=_f(L1), L2=_f(L2), centre_x=float(centre_x))
