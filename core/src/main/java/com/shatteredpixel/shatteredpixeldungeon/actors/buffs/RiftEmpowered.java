/*
 * Shattered Pixel Dungeon 모드: 깨어진 이차원(26~29층)의 몹
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ElmoParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SnowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.levels.ShatteredDimensionLevel;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Arrays;

//깨어진 이차원(26~29층)의 균열에 물든 몹 (12-20 밤)
// - 층마다 그 지역 몹: 26 하수도 · 27 감옥 · 28 광산 · 29 드워프 도시
// - 능력치: 원작 '승천 도전'의 몹별 배율(하수도 몹 ×8~10 … 도시 몹 ×1.33~1.67, 26층 근처 세기로 맞춘 값)에
//   층마다 5%씩 더 (26층 ×1 · 27층 ×1.05 · 28층 ×1.1 · 29층 ×1.15). 체력·명중·회피·근접 피해·방어·주문 피해에 걸림
//   (AscensionChallenge.statModifier 가 이 층의 적에게는 이 값을 돌려줌 — 소환·분열한 몹도 같음)
// - 경험치: 원래 경험치가 있는 몹은 11~14 (지옥 몹 정도), 최대 레벨 30
// - 특수 능력: 종마다 하나씩 (아래 Kind)
public class RiftEmpowered extends Buff {

	{
		type = buffType.NEUTRAL;
		revivePersists = true;
	}

	public enum Kind {
		NONE,
		//하수도
		RENDING_BITE, VENOM, FRENZY, LEECH, PINCH, ACID,
		//감옥
		BONE_ARMOR, SMOKE, STATIC, SUNDER, DARK_MEND,
		//광산
		SCREECH, SHOVE, WARD, SNARE, PLATING,
		//드워프 도시
		ROT, ELEMENT_BURST, FLURRY, SHADOW_MEND, GOLEM_PLATING
	}

	public Kind kind = Kind.NONE;
	private int wardCD = 4;

	// ───── 층 판정·배율 ─────

	public static boolean active(){
		return Dungeon.level instanceof ShatteredDimensionLevel && Dungeon.depth >= 26 && Dungeon.depth <= 29;
	}

	//이 층의 적이면 능력치 배율, 아니면 -1 (AscensionChallenge.statModifier 가 먼저 봄)
	public static float modifier( Char ch ){
		if (!active() || !(ch instanceof Mob) || ch.alignment != Char.Alignment.ENEMY) return -1;
		float base = AscensionChallenge.baseModifier( ch );
		return base * (1f + 0.05f * (Dungeon.depth - 26));
	}

	//층마다 나오는 몹 (원작 그 지역의 마지막 층 구성, 희귀 변종은 MobSpawner 가 바꿔 넣음)
	public static ArrayList<Class<? extends Mob>> rotation( int depth ){
		switch (depth){
			case 26: default:
				return new ArrayList<>( Arrays.asList(
						Rat.class, Snake.class, Gnoll.class, Gnoll.class, Swarm.class,
						Crab.class, Crab.class, Slime.class, Slime.class ) );
			case 27:
				return new ArrayList<>( Arrays.asList(
						Skeleton.class, Skeleton.class, Thief.class, DM100.class, DM100.class,
						Guard.class, Guard.class, Necromancer.class ) );
			case 28:
				return new ArrayList<>( Arrays.asList(
						Bat.class, Brute.class, Brute.class, Shaman.random(), Shaman.random(),
						Spinner.class, DM200.class, DM200.class ) );
			case 29:
				return new ArrayList<>( Arrays.asList(
						Ghoul.class, Elemental.random(), Elemental.random(), Warlock.class, Warlock.class,
						Monk.class, Monk.class, Golem.class ) );
		}
	}

	//처음 층에 놓일 때 (Mob.onAdd): 경험치·최대 레벨, 능력 버프
	public static void prepare( Mob m ){
		if (!active() || m.alignment != Char.Alignment.ENEMY) return;
		Kind k = kindOf( m );
		RiftEmpowered b = Buff.affect( m, RiftEmpowered.class );
		b.kind = k;
	}

	//경험치는 몹 저장에 들어가지 않으므로 붙을 때마다(불러올 때도) 다시 올림
	@Override
	public boolean attachTo( Char target ) {
		if (super.attachTo( target )){
			if (target instanceof Mob && Dungeon.depth >= 26 && Dungeon.depth <= 29){
				((Mob) target).EXP = riftExp( ((Mob) target).EXP );
			}
			return true;
		}
		return false;
	}

	public static int riftExp( int exp ){
		if (exp <= 0) return exp;
		return Math.max( exp, 11 + (Dungeon.depth - 26) );
	}

	private static Kind kindOf( Mob m ){
		if (m instanceof Rat) return Kind.RENDING_BITE;
		if (m instanceof Snake) return Kind.VENOM;
		if (m instanceof Gnoll) return Kind.FRENZY;
		if (m instanceof Swarm) return Kind.LEECH;
		if (m instanceof Crab) return Kind.PINCH;
		if (m instanceof Slime) return Kind.ACID;
		if (m instanceof Skeleton) return Kind.BONE_ARMOR;
		if (m instanceof Thief) return Kind.SMOKE;
		if (m instanceof DM100) return Kind.STATIC;
		if (m instanceof Guard) return Kind.SUNDER;
		if (m instanceof Necromancer) return Kind.DARK_MEND;
		if (m instanceof Bat) return Kind.SCREECH;
		if (m instanceof Brute) return Kind.SHOVE;
		if (m instanceof Shaman) return Kind.WARD;
		if (m instanceof Spinner) return Kind.SNARE;
		if (m instanceof DM200) return Kind.PLATING;
		if (m instanceof Ghoul) return Kind.ROT;
		if (m instanceof Elemental) return Kind.ELEMENT_BURST;
		if (m instanceof Monk) return Kind.FLURRY;
		if (m instanceof Warlock) return Kind.SHADOW_MEND;
		if (m instanceof Golem) return Kind.GOLEM_PLATING;
		return Kind.NONE;
	}

	private static Kind kind( Char ch ){
		if (ch == null) return Kind.NONE;
		RiftEmpowered b = ch.buff( RiftEmpowered.class );
		return b == null || ch.alignment != Char.Alignment.ENEMY ? Kind.NONE : b.kind;
	}

	// ───── 걸개 (Char.attack · Char.damage · Mob.die) ─────

	//근접 피해 배율: 놀 '광분'(체력 절반 아래 ×1.5) · 수도승 '연타'(25% ×1.6)
	public static float meleeFactor( Char attacker ){
		switch (kind( attacker )){
			case FRENZY:
				return attacker.HP * 2 < attacker.HT ? 1.5f : 1f;
			case FLURRY:
				if (Random.Int( 4 ) == 0){
					if (attacker.sprite != null) attacker.sprite.showStatus( CharSprite.WARNING, Messages.get( RiftEmpowered.class, "flurry" ) );
					return 1.6f;
				}
				return 1f;
			default:
				return 1f;
		}
	}

	//근접으로 맞힌 뒤: 상태 이상·흡혈·밀치기
	public static int afterAttack( Char attacker, Char enemy, int dmg ){
		Kind k = kind( attacker );
		if (k == Kind.NONE || enemy == null || dmg <= 0 || !enemy.isAlive()) return dmg;
		switch (k){
			case RENDING_BITE:
				Buff.affect( enemy, Bleeding.class ).set( Math.max( 3, dmg * 0.4f ) );
				break;
			case VENOM:
				Buff.affect( enemy, Poison.class ).set( 4 + dmg / 3f );
				break;
			case LEECH: {
				int heal = Math.min( attacker.HT - attacker.HP, Math.round( dmg * 0.4f ) );
				if (heal > 0){
					attacker.HP += heal;
					if (attacker.sprite != null) attacker.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				}
				break;
			}
			case PINCH:
				Buff.prolong( enemy, Cripple.class, 3f );
				break;
			case ACID:
				Buff.affect( enemy, Ooze.class ).set( Ooze.DURATION );
				break;
			case SMOKE:
				Buff.prolong( enemy, Blindness.class, 2f );
				if (enemy.sprite != null) CellEmitter.get( enemy.pos ).burst( Speck.factory( Speck.SMOKE ), 4 );
				break;
			case SUNDER:
				Buff.prolong( enemy, Vulnerable.class, 3f );
				break;
			case SCREECH:
				Buff.prolong( enemy, Vertigo.class, 2f );
				break;
			case SHOVE:
				if (Random.Int( 2 ) == 0 && !Char.hasProp( enemy, Char.Property.IMMOVABLE )){
					Ballistica trajectory = new Ballistica( attacker.pos, enemy.pos, Ballistica.STOP_TARGET );
					trajectory = new Ballistica( trajectory.collisionPos, trajectory.path.get( trajectory.path.size() - 1 ), Ballistica.PROJECTILE );
					WandOfBlastWave.throwChar( enemy, trajectory, 1, false, true, attacker );
				}
				break;
			case SNARE:
				Buff.prolong( enemy, Slow.class, 2f );
				break;
			case ROT:
				Buff.prolong( enemy, Weakness.class, 4f );
				break;
			default:
				break;
		}
		return dmg;
	}

	//근접으로 맞았을 때: DM-100 '정전기' — 때린 쪽에 번개
	public static void onDefend( Char defender, Char attacker ){
		if (kind( defender ) != Kind.STATIC || attacker == null || !attacker.isAlive()) return;
		if (!Dungeon.level.adjacent( defender.pos, attacker.pos )) return;
		int dmg = Random.NormalIntRange( 4, 8 ) + Dungeon.depth / 4;
		attacker.damage( dmg, new Electricity() );
		if (defender.sprite != null && defender.sprite.parent != null){
			defender.sprite.parent.addToFront( new Lightning( defender.pos, attacker.pos, null ) );
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.3f );
		}
		if (attacker == Dungeon.hero && !attacker.isAlive()){
			Dungeon.fail( defender );
		}
	}

	//받는 피해: 해골 '뼈 갑옷'(물리 ×0.75) · DM-200 '장갑판'(×0.8) · 골렘 '차원 장갑'(×0.75)
	public static int damageTaken( Char ch, int dmg, Object src ){
		switch (kind( ch )){
			case BONE_ARMOR:
				return src instanceof Char ? (int) Math.ceil( dmg * 0.75f ) : dmg;
			case PLATING:
				return (int) Math.ceil( dmg * 0.8f );
			case GOLEM_PLATING:
				return (int) Math.ceil( dmg * 0.75f );
			default:
				return dmg;
		}
	}

	//쓰러질 때: 원소 정령 '원소 폭주' — 둘레 한 칸에 제 원소를 터뜨림 (최대 체력의 10%)
	public static void onDie( Mob m ){
		if (kind( m ) != Kind.ELEMENT_BURST) return;
		int dmg = Math.max( 4, Math.round( m.HT * 0.1f ) );
		for (int o : PathFinder.NEIGHBOURS8){
			int c = m.pos + o;
			if (c < 0 || c >= Dungeon.level.length()) continue;
			burstFx( m, c );
			Char ch = Actor.findChar( c );
			if (ch == null || ch instanceof Elemental || !ch.isAlive()) continue;
			ch.damage( dmg, m );
			if (ch.isAlive()){
				if (m instanceof Elemental.FireElemental && !ch.isImmune( Burning.class )) Buff.affect( ch, Burning.class ).reignite( ch, 4f );
				else if (m instanceof Elemental.FrostElemental) Buff.prolong( ch, Chill.class, 4f );
				else if (m instanceof Elemental.ShockElemental) Buff.prolong( ch, Vertigo.class, 2f );
				else if (m instanceof Elemental.ChaosElemental) Buff.prolong( ch, Weakness.class, 4f );
			} else if (ch == Dungeon.hero){
				Dungeon.fail( m );
			}
		}
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
	}

	private static void burstFx( Mob m, int c ){
		if (!Dungeon.level.heroFOV[c]) return;
		if (m instanceof Elemental.FrostElemental) CellEmitter.get( c ).burst( SnowParticle.FACTORY, 6 );
		else if (m instanceof Elemental.ShockElemental) CellEmitter.get( c ).burst( SparkParticle.FACTORY, 6 );
		else if (m instanceof Elemental.ChaosElemental) CellEmitter.get( c ).burst( ShadowParticle.UP, 6 );
		else CellEmitter.get( c ).burst( FlameParticle.FACTORY, 6 );
	}

	// ───── 매 턴: 회복·보호막 ─────

	@Override
	public boolean act() {
		Char ch = target;
		if (ch != null && ch.isAlive() && ch.alignment == Char.Alignment.ENEMY){
			switch (kind){
				case DARK_MEND: case SHADOW_MEND:
					//강령술사 '죽음의 기운' · 흑마법사 '그림자 회복': 매 턴 최대 체력의 2%
					if (ch.HP < ch.HT){
						ch.HP = Math.min( ch.HT, ch.HP + Math.max( 1, Math.round( ch.HT * 0.02f ) ) );
						if (ch.sprite != null && ch.sprite.visible && Random.Int( 4 ) == 0){
							ch.sprite.emitter().burst( ShadowParticle.UP, 2 );
						}
					}
					break;
				case WARD:
					//주술사 '균열 결계': 영웅이 보이면 10턴마다 최대 체력 15% 보호막
					if (wardCD > 0) wardCD--;
					else if (Dungeon.hero != null && ch.fieldOfView != null && ch.fieldOfView.length > Dungeon.hero.pos
							&& ch.fieldOfView[Dungeon.hero.pos]){
						Buff.affect( ch, Barrier.class ).setShield( Math.round( ch.HT * 0.15f ) );
						if (ch.sprite != null && ch.sprite.visible) ch.sprite.emitter().burst( ElmoParticle.FACTORY, 6 );
						wardCD = 10;
					}
					break;
				default:
					break;
			}
		}
		spend( TICK );
		return true;
	}

	// ───── 표시 ─────

	@Override
	public int icon() {
		return kind == Kind.NONE ? BuffIndicator.NONE : BuffIndicator.UPGRADE;
	}

	@Override
	public void tintIcon( Image icon ) {
		icon.hardlight( 0xB070FF );
	}

	@Override
	public String name() {
		return Messages.get( this, "name" );
	}

	@Override
	public String desc() {
		return Messages.get( this, "desc" ) + "\n\n_" + Messages.get( this, "k_" + kind.name().toLowerCase( java.util.Locale.ENGLISH ) )
				+ "_: " + Messages.get( this, "d_" + kind.name().toLowerCase( java.util.Locale.ENGLISH ) );
	}

	private static final String KIND = "kind";
	private static final String WARD_CD = "ward_cd";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( KIND, kind );
		bundle.put( WARD_CD, wardCD );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		kind = bundle.getEnum( KIND, Kind.class );
		wardCD = bundle.getInt( WARD_CD );
	}
}
