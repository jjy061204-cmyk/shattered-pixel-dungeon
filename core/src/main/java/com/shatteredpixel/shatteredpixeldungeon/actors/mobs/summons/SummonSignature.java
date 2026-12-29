/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 4성 이상 소환수의 전용 평타와 고유기 덧효과 (12-24)
 *  - 평타: 때릴 때마다 그 소환수만의 이펙트, 네 번째 공격마다 전용 효과(Basic)
 *  - 고유기: TamerPartner.Active의 SM_<이름> (소환수 창에서 직접 씀) — 여기 Extra가 덧붙는 효과, 이펙트는 SummonFx.ULT
 *  차례 = effects/summon_*.png의 줄 (tools/art-src/summoner/summon_fx.py SPEC). 이름 = Species SM_ 뒤
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ExplorerTools;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.LegendFx;
import com.shatteredpixel.shatteredpixeldungeon.effects.SkillFx;
import com.shatteredpixel.shatteredpixeldungeon.effects.SummonFx;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite;
import com.watabou.utils.PathFinder;

import java.util.HashMap;

public enum SummonSignature {

	MONOLITH_GOLEM( Basic.SPLASH, 0.35f, Cripple.class, 2, false, Extra.SHIELD_SELF, 0.12f, 0x90F4FF ),
	MINOTAUR( Basic.KNOCK, 0.2f, null, 0, false, Extra.KNOCK, 2, 0xFFB454 ),
	HARPY( Basic.EXTRA, 0.25f, Bleeding.class, 0, false, Extra.HASTE, 4, 0xFFD0A8 ),
	SIREN( Basic.DEBUFF, 0, Vertigo.class, 2, false, Extra.NONE, 0, 0xC4A8FC ),
	MERMAID( Basic.HEAL, 0.03f, null, 0, false, Extra.SHIELD_ALL, 0.08f, 0x9CE8FC ),
	GRIFFIN( Basic.EXTRA, 0.3f, null, 0, false, Extra.NONE, 0, 0xFFE08C ),
	UNICORN( Basic.SHIELD, 0.05f, null, 0, false, Extra.HASTE_ALL, 4, 0xFF9CD4 ),
	DULLAHAN( Basic.DRAIN, 0.3f, null, 0, false, Extra.HEAL_SELF, 0.12f, 0x88FCD0 ),
	SLIME_KING( Basic.SPLASH, 0.35f, Cripple.class, 2, false, Extra.HEAL_SELF, 0.15f, 0x7CF080 ),
	GLACIER_SLIME( Basic.SPLASH, 0.25f, Chill.class, 3, false, Extra.SHIELD_SELF, 0.1f, 0xB8ECFF ),
	VOLCANO_SLIME( Basic.SPLASH, 0.3f, Burning.class, 0, false, Extra.NONE, 0, 0xFFC048 ),
	ABYSS_SLIME( Basic.DRAIN, 0.35f, null, 0, true, Extra.HEAL_SELF, 0.12f, 0xE07CF4 ),
	GOBLIN_KING( Basic.EXTRA, 0.25f, Burning.class, 0, false, Extra.NONE, 0, 0xB0FF74 ),
	EARTH_LORD( Basic.SPLASH, 0.3f, Cripple.class, 2, false, Extra.SHIELD_ALL, 0.07f, 0xFFB83C ),
	FAIRY_QUEEN( Basic.HEAL, 0.03f, null, 0, false, Extra.SHIELD_ALL, 0.08f, 0xFFD0E8 ),
	MOON_RABBIT( Basic.EXTRA, 0.3f, null, 0, false, Extra.HASTE, 5, 0xC8D8FF ),
	MUSH_LORD( Basic.SPLASH, 0.2f, Poison.class, 0, false, Extra.HEAL_ALL, 0.06f, 0xD45CB4 ),
	AURORA_FLY( Basic.SPLASH, 0.3f, Blindness.class, 1, false, Extra.NONE, 0, 0x54E8B4 ),
	DRAGON_KOBOLD( Basic.EXTRA, 0.25f, Burning.class, 0, false, Extra.NONE, 0, 0xFFC850 ),
	FENRIR( Basic.EXTRA, 0.3f, Bleeding.class, 0, false, Extra.HEAL_SELF, 0.1f, 0xC4F0FF ),
	MOUNTAIN_TURTLE( Basic.SHIELD, 0.05f, null, 0, false, Extra.HEAL_ALL, 0.05f, 0xCCE078 ),
	ELDER_TREANT( Basic.DEBUFF, 0, Roots.class, 1, false, Extra.HEAL_ALL, 0.06f, 0xBCE468 ),
	FROG_KING( Basic.EXTRA, 0.3f, null, 0, true, Extra.HASTE, 4, 0xFFB8D0 ),
	BASILISK( Basic.DEBUFF, 0, Cripple.class, 3, false, Extra.NONE, 0, 0xD8E070 ),
	ASTREA( Basic.SPLASH, 0.4f, null, 0, false, Extra.NONE, 0, 0xD8ECFF ),
	LUNARIS( Basic.SPLASH, 0.35f, null, 0, false, Extra.NONE, 0, 0xD4C0FF ),
	ELYSIA( Basic.HEAL, 0.04f, null, 0, false, Extra.SHIELD_ALL, 0.1f, 0xFFF0B0 ),
	GARON( Basic.EXTRA, 0.4f, null, 0, false, Extra.KNOCK, 2, 0xFFB068 ),
	SILPHINA( Basic.EXTRA, 0.35f, null, 0, false, Extra.HASTE, 4, 0xC0FCA0 ),
	BARKAN( Basic.SHIELD, 0.07f, null, 0, false, Extra.NONE, 0, 0xD4E0FC ),
	KAEL( Basic.EXTRA, 0.35f, Bleeding.class, 0, false, Extra.STEALTH, 3, 0xFF5C78 ),
	FREYA( Basic.SPLASH, 0.3f, Chill.class, 3, false, Extra.NONE, 0, 0xD0F4FF );

	//네 번째 평타마다: SPLASH 적 둘레 1칸에 공격력 a 피해(+나쁜 효과) · EXTRA 피해 +a · KNOCK 피해 +a와 밀치기 · DEBUFF 나쁜 효과
	//  HEAL 소환사와 자신 최대 체력의 a 회복 · SHIELD 소환사에게 최대 체력 a 보호막 · DRAIN 준 피해의 a만큼 자신 회복
	public enum Basic { SPLASH, EXTRA, KNOCK, DEBUFF, HEAL, SHIELD, DRAIN }

	//고유기에 덧붙는 효과
	public enum Extra { NONE, SHIELD_SELF, SHIELD_ALL, HEAL_SELF, HEAL_ALL, HASTE, HASTE_ALL, KNOCK, STEALTH }

	public static final int EVERY = 4;

	public final Basic basic;
	public final float a;
	public final Class<? extends Buff> buff;
	public final int dur;
	public final boolean lash;      //원거리 공격이 투사체가 아니라 혀·촉수
	public final Extra extra;
	public final float ea;
	public final int color;

	SummonSignature( Basic basic, float a, Class<? extends Buff> buff, int dur, boolean lash, Extra extra, float ea, int color ){
		this.basic = basic; this.a = a; this.buff = buff; this.dur = dur; this.lash = lash; this.extra = extra; this.ea = ea; this.color = color;
	}

	private static final HashMap<Class<?>, SummonSignature> CACHE = new HashMap<>();

	//4성 이상 소환수가 아니면 null
	public static SummonSignature of( Char c ){
		if (!(c instanceof SummonMob)) return null;
		if (CACHE.containsKey( c.getClass() )) return CACHE.get( c.getClass() );
		SummonSignature s = null;
		try {
			s = valueOf( ((SummonMob) c).species().name().substring( 3 ) );
		} catch (Exception ignored){}
		CACHE.put( c.getClass(), s );
		return s;
	}

	public String title(){
		return Messages.get( SummonMob.class, "basic_" + name().toLowerCase( java.util.Locale.ROOT ) );
	}

	public String desc(){
		String bn = buff == null ? "" : Messages.get( buff, "name" );
		return Messages.get( SummonMob.class, "basicdesc_" + basic.name().toLowerCase( java.util.Locale.ROOT ) + (buff != null && basic != Basic.DEBUFF ? "_buff" : ""),
				Math.round( a * 100 ), bn );
	}

	private static boolean flip( Char from, Char to ){
		int w = Dungeon.level.width();
		return to.pos % w < from.pos % w;
	}

	private static int part( Char c, float r ){
		return Math.max( 1, Math.round( c.HT * r ) );
	}

	// ───── 평타: 맞힐 때마다 부름. 바뀐 피해를 돌려줌
	int onBasic( SummonMob m, Char enemy, int damage ){
		if (enemy == null || Dungeon.level == null) return damage;
		boolean big = ++m.basicHits % EVERY == 0;
		//평타 이펙트는 늘 단순하게 (모양 하나). 화려한 이펙트는 배운 기술이 터질 때만 — skillFx
		SkillFx.basic( ordinal(), enemy.pos, flip( m, enemy ) );
		if (!big) return damage;
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		switch (basic){
			case SPLASH: {
				int dmg = Math.max( 1, Math.round( m.damageRoll() * (b == null ? 1f : b.dmgMul()) * a ) );
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar( enemy.pos + n );
					if (ch == null || ch == enemy || ch.alignment != Char.Alignment.ENEMY || !ch.isAlive()) continue;
					TamerPartner.hit( ch, dmg, m );
					SkillFx.basic( ordinal(), ch.pos, flip( m, ch ) );
					if (buff != null) TamerPartner.debuff( ch, buff, dur, m );
				}
				if (buff != null) TamerPartner.debuff( enemy, buff, dur, m );
				break;
			}
			case KNOCK:
				damage = Math.round( damage * (1f + a) );
				knock( m, enemy, 1 );
				break;
			case EXTRA:
				damage = Math.round( damage * (1f + a) );
				if (buff != null) TamerPartner.debuff( enemy, buff, dur, m );
				break;
			case DEBUFF:
				if (!(buff == Roots.class && enemy.flying)) TamerPartner.debuff( enemy, buff, dur, m );
				break;
			case HEAL:
				if (Dungeon.hero != null && Dungeon.hero.isAlive()){
					TamerPartner.heal( Dungeon.hero, part( Dungeon.hero, a ) );
				}
				TamerPartner.heal( m, part( m, a ) );
				break;
			case SHIELD:
				if (Dungeon.hero != null && Dungeon.hero.isAlive()) shield( Dungeon.hero, a );
				break;
			case DRAIN:
				TamerPartner.heal( m, Math.max( 1, Math.round( damage * a ) ) );
				break;
		}
		return damage;
	}

	private void knock( Mob m, Char t, int power ){
		if (t == null || !t.isAlive() || Char.hasProp( t, Char.Property.IMMOVABLE ) || !Dungeon.level.adjacent( m.pos, t.pos )) return;
		Ballistica path = new Ballistica( t.pos, Ballistica.beyond( m.pos, t.pos ), Ballistica.MAGIC_BOLT );
		WandOfBlastWave.throwChar( t, path, power, false, true, m );
	}

	//지금 보호막보다 클 때만 새로 씌움
	private void shield( Char c, float r ){
		Buff.affect( c, Barrier.class ).setShield( part( c, r ) );
	}

	// ───── 고유기
	//쓰는 모습
	public static void cast( Mob m, Char t ){
		if (m.sprite instanceof SummonSprite){
			if (t != null) m.sprite.turnTo( m.pos, t.pos );
			((SummonSprite) m.sprite).cast();
		}
	}

	//tpos: 노린 적이 있던 칸 (없으면 자기 자리), from: 뛰어들기 전 자리
	public void onActive( Mob m, TamerPartner.Active act, Char t, int tpos ){
		int at = tpos;
		float sc = 1f;
		switch (act.kind){
			case NOVA: at = m.pos; sc = act.range >= 3 ? 1.75f : 1.35f; break;
			case GUARD: case HEAL: case RAGE: case STEALTH: at = m.pos; sc = 1.25f; break;
			case PULL: at = t == null ? tpos : t.pos; break;
			default: break;
		}
		SummonFx.show( SummonFx.ULT, ordinal(), at, sc, t != null && flip( m, t ), act.kind == TamerPartner.ActKind.LINE ? 0.1f : 0 );
		//모두를 돕는 고유기는 소환사와 다른 소환수에게도 작은 이펙트
		if (act.kind == TamerPartner.ActKind.HEAL || act.kind == TamerPartner.ActKind.GUARD || act.kind == TamerPartner.ActKind.RAGE){
			int row = act.kind == TamerPartner.ActKind.HEAL ? SummonFx.HEAL : act.kind == TamerPartner.ActKind.GUARD ? SummonFx.WARD : SummonFx.ROAR;
			if (Dungeon.hero.isAlive()) SummonFx.skill( row, Dungeon.hero.pos, color, 1f, false );
			if (act.kind != TamerPartner.ActKind.GUARD) for (Mob p : TamerPartner.activePartners()) if (p != m) SummonFx.skill( row, p.pos, color, 1f, false );
		}
		switch (extra){
			case SHIELD_SELF: shield( m, ea ); break;
			case SHIELD_ALL:
				if (Dungeon.hero.isAlive()) shield( Dungeon.hero, ea );
				for (Mob p : TamerPartner.activePartners()) shield( p, ea );
				break;
			case HEAL_SELF: TamerPartner.heal( m, part( m, ea ) ); break;
			case HEAL_ALL:
				if (Dungeon.hero.isAlive()){
					TamerPartner.heal( Dungeon.hero, part( Dungeon.hero, ea ) );
					SummonFx.skill( SummonFx.HEAL, Dungeon.hero.pos, color, 1f, false );
				}
				for (Mob p : TamerPartner.activePartners()) TamerPartner.heal( p, part( p, ea ) );
				break;
			case HASTE: Buff.prolong( m, Adrenaline.class, ea ); break;
			case HASTE_ALL:
				if (Dungeon.hero.isAlive()) Buff.prolong( Dungeon.hero, ExplorerTools.Sprint.class, ea );
				for (Mob p : TamerPartner.activePartners()) Buff.prolong( p, ExplorerTools.Sprint.class, ea );
				break;
			case KNOCK: knock( m, t, (int) ea ); break;
			case STEALTH: Buff.affect( m, Invisibility.class, ea ); break;
			default: break;
		}
	}

	public String extraDesc(){
		if (extra == Extra.NONE) return "";
		int v = extra == Extra.HASTE || extra == Extra.HASTE_ALL || extra == Extra.KNOCK || extra == Extra.STEALTH ? (int) ea : Math.round( ea * 100 );
		return Messages.get( SummonMob.class, "extra_" + extra.name().toLowerCase( java.util.Locale.ROOT ), v );
	}

	//원거리 공격: 투사체 또는 혀·촉수. skill: 배운 기술·고유기로 쏠 때만 화려한 투사체
	public void shoot( CharSprite from, int cell, com.watabou.utils.Callback callback, boolean skill ){
		int lg = LegendFx.index( this );
		if (lash) SummonFx.lash( ordinal(), from, cell, callback );
		else if (!skill) SkillFx.bolt( ordinal(), from, cell, callback );
		else if (lg >= 0) LegendFx.bolt( lg, from.ch == null ? cell : from.ch.pos, from, cell, callback );
		else SummonFx.bolt( ordinal(), from, cell, callback );
	}

	//이번 원거리 공격에 배운 원거리 기술(연사·사거리 강화)이 실리는지. 사거리 강화는 늘 걸리므로 세 번에 한 번만 보여 줌
	public static boolean skilledShot( SummonMob m, int cell ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return false;
		int dist = Dungeon.level.distance( m.pos, cell );
		for (TamerPartner.Skill s : b.skills){
			if (s.tpl == TamerPartner.Tpl.BARRAGE && b.ready( s )) return true;
			if (s.tpl == TamerPartner.Tpl.RANGED_BONUS && dist >= (int) s.b && m.basicHits % 3 == 0) return true;
		}
		return false;
	}

	// ───── 배운 기술이 터질 때의 이펙트
	//때리면서 걸리는 기술: 한 번 때릴 때 하나만 보여 줌
	private static boolean onHit( TamerPartner.Tpl t ){
		switch (t){
			case ON_HIT: case HIT_EXTRA: case HIT_HEAL: case BONUS_VS: case KNOCK: case EXECUTE: case AMBUSH: case DOUBLE:
			case MARK: case STEAL: case CLEAVE: case CHAIN: case LOW_HP_DMG:
				return true;
			default:
				return false;
		}
	}

	//조건만 맞으면 매번 걸리는 기술: 네 번 때리는 동안 한 번만
	private static boolean constant( TamerPartner.Tpl t ){
		switch (t){
			case BONUS_VS: case HIT_HEAL: case CLEAVE: case MARK: case LOW_HP_DMG: case REFLECT: case THORN_AURA:
				return true;
			default:
				return false;
		}
	}

	public static void skillFx( Mob mob, TamerPartner.Skill s, Char enemy ){
		SummonSignature sg = of( mob );
		if (sg == null || Dungeon.level == null || mob.sprite == null) return;
		SummonMob m = (SummonMob) mob;
		if (constant( s.tpl )){
			Integer last = m.fxLast.get( s );
			if (last != null && m.basicHits - last < EVERY) return;
		}
		if (onHit( s.tpl )){
			if (m.fxHit == m.basicHits) return;
			m.fxHit = m.basicHits;
		}
		m.fxLast.put( s, m.basicHits );

		int row = sg.ordinal(), self = m.pos, foe = enemy == null ? m.pos : enemy.pos;
		boolean fl = enemy != null && flip( m, enemy );
		int lg = LegendFx.index( sg );
		if (lg >= 0 && LegendFx.skill( lg, s.tpl, self, foe )) return;
		if (sg.ownFx( s.tpl, self, foe, fl )) return;

		int key = SkillFx.ofBuff( s.buff ), hero = Dungeon.hero.pos;
		switch (s.tpl){
			case PULSE_DEBUFF:
				SkillFx.show( row, SkillFx.PULSE, self, s.tint, 1.25f, false, 0 );
				int n = 0;
				for (Mob e : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (n < 5 && e.alignment == Char.Alignment.ENEMY && e.isAlive() && Dungeon.level.distance( self, e.pos ) <= (int) s.a){
						SkillFx.show( row, key < 0 ? SkillFx.SPARK : key, e.pos, s.tint, 1f, false, 0.12f );
						n++;
					}
				}
				break;
			case PULSE_DAMAGE: case FAINT_BURST:
				SkillFx.show( row, SkillFx.QUAKE, self, s.tint, 1.5f, false, 0 );
				if (key >= 0 && foe != self) SkillFx.show( row, key, foe, s.tint, 1f, false, 0.12f );
				break;
			case ON_HIT: case BONUS_VS:
				SkillFx.show( row, key < 0 ? SkillFx.STRIKE : key, foe, s.tint, 1f, fl, 0 );
				break;
			case SPIT:
				SkillFx.show( row, key < 0 ? SkillFx.SPIT : key, foe, s.tint, 1f, fl, 0.1f );
				break;
			case HIT_EXTRA: case DOUBLE: case AMBUSH:   SkillFx.show( row, SkillFx.STRIKE, foe, s.tint, 1f, fl, 0 ); break;
			case BARRAGE:       SkillFx.show( row, SkillFx.SPIT, foe, s.tint, 1.25f, fl, 0 ); break;
			case CLEAVE:        SkillFx.show( row, SkillFx.SWEEP, foe, s.tint, 1.25f, fl, 0 ); break;
			case CHAIN:         SkillFx.show( row, SkillFx.CHAIN, foe, s.tint, 1.25f, fl, 0 ); break;
			case EXECUTE:       SkillFx.show( row, SkillFx.EXECUTE, foe, s.tint, 1f, fl, 0 ); break;
			case KNOCK:         SkillFx.show( row, SkillFx.KNOCK, foe, s.tint, 1f, fl, 0 ); break;
			case DASH:          SkillFx.show( row, SkillFx.DASH, foe, s.tint, 1f, fl, 0 ); break;
			case HASTE_ON_HIT:  SkillFx.show( row, SkillFx.DASH, self, s.tint, 1f, fl, 0 ); break;
			case MARK:          SkillFx.show( row, SkillFx.MARK, foe, s.tint, 1f, false, 0 ); break;
			case COUNTER:       SkillFx.show( row, SkillFx.COUNTER, foe, s.tint, 1f, fl, 0 ); break;
			case HIT_HEAL: case DEVOUR:  SkillFx.show( row, SkillFx.DRAIN, self, s.tint, 1f, false, 0 ); break;
			case LOW_HP_DMG: case KILL_FRENZY:  SkillFx.show( row, SkillFx.RAGE, self, s.tint, 1f, false, 0 ); break;
			case REFLECT: case THORN_AURA:      SkillFx.show( row, SkillFx.THORN, self, s.tint, 1f, false, 0 ); break;
			case BARRIER: case LAST_STAND:      SkillFx.show( row, SkillFx.WARD, self, s.tint, 1f, false, 0 ); break;
			case TAUNT:         SkillFx.show( row, SkillFx.ROAR, self, s.tint, 1f, false, 0 ); break;
			case SHIELD_TAMER:  SkillFx.show( row, SkillFx.GUARD, hero, s.tint, 1f, false, 0 ); break;
			case HEAL_ALLY:
				SkillFx.show( row, SkillFx.HEAL, hero, s.tint, 1f, false, 0 );
				SkillFx.show( row, SkillFx.HEAL, self, s.tint, 1f, false, 0 );
				break;
			case HEAL_SELF: case SHED: case KILL_HEAL:  SkillFx.show( row, SkillFx.HEAL, self, s.tint, 1f, false, 0 ); break;
			case STEAL:         SkillFx.show( row, SkillFx.COIN, foe, s.tint, 1f, false, 0 ); break;
			case STEALTH_KILL:  SkillFx.show( row, SkillFx.VANISH, self, s.tint, 1f, false, 0 ); break;
			default: break;
		}
	}

	//기존 4성 여덟: 종의 정밀 이펙트(effects/summon4)를 그 그림에 어울리는 배운 기술에
	private boolean ownFx( TamerPartner.Tpl t, int self, int foe, boolean fl ){
		int type, at = foe;
		boolean dash = t == TamerPartner.Tpl.DASH, knock = t == TamerPartner.Tpl.KNOCK, guard = t == TamerPartner.Tpl.SHIELD_TAMER, wave = t == TamerPartner.Tpl.PULSE_DEBUFF;
		switch (this){
			case MONOLITH_GOLEM:    //대지 진동: 솟는 거석
				if (t != TamerPartner.Tpl.PULSE_DAMAGE) return false;
				type = SummonFx.BIG; at = self; break;
			case MINOTAUR:          //뿔 돌진 · 쌍날 도끼
				if (dash) type = SummonFx.BIG;
				else if (t == TamerPartner.Tpl.CLEAVE) type = SummonFx.HIT;
				else return false;
				break;
			case HARPY:             //급강하 · 발톱 할퀴기
				if (dash) type = SummonFx.BIG;
				else if (t == TamerPartner.Tpl.ON_HIT) type = SummonFx.HIT;
				else return false;
				break;
			case SIREN:             //세이렌의 선율 · 홀리는 노래·메아리
				if (wave){ type = SummonFx.BIG; at = self; }
				else if (t == TamerPartner.Tpl.ON_HIT || t == TamerPartner.Tpl.DOUBLE) type = SummonFx.HIT;
				else return false;
				break;
			case MERMAID:           //물방울 보호막 · 파도 밀기
				if (guard){ type = SummonFx.BIG; at = Dungeon.hero.pos; }
				else if (knock) type = SummonFx.HIT;
				else return false;
				break;
			case GRIFFIN:           //하늘 강하 · 사자 발톱
				if (dash) type = SummonFx.BIG;
				else if (t == TamerPartner.Tpl.HIT_EXTRA) type = SummonFx.HIT;
				else return false;
				break;
			case UNICORN:           //순백의 가호 · 뿔 돌격
				if (guard){ type = SummonFx.BIG; at = Dungeon.hero.pos; }
				else if (dash) type = SummonFx.HIT;
				else return false;
				break;
			case DULLAHAN:          //머리의 울음 · 목 베기
				if (wave){ type = SummonFx.BIG; at = self; }
				else if (t == TamerPartner.Tpl.EXECUTE) type = SummonFx.HIT;
				else return false;
				break;
			default:
				return false;
		}
		SummonFx.show( type, ordinal(), at, 1f, fl, 0 );
		return true;
	}
}
