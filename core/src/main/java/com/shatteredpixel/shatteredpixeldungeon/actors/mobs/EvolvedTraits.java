/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 진화형이 타고난 전용 능력 (12-27). 어떤 모습이 어떤 능력을 지니는지는 OF 한 곳
 *  - 희귀 개체의 전용 기술(Bond.exclusive)과는 따로라서, 희귀 개체가 진화하면 둘 다 지님 (Bond.innate)
 *  - 종마다 이미 있는 고유 기술·원래 능력과 겹치지 않게 정함. 부르는 곳은 TamerPartner의 갈고리들
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner.Bond;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner.Skill;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.Javelin;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashMap;

public class EvolvedTraits {

	private static final HashMap<Class<? extends Mob>, Skill> OF = new HashMap<>();
	static {
		OF.put( EvolvedMobs.PlagueRat.class, Skill.EV_PLAGUE );
		OF.put( EvolvedMobs.Cobra.class, Skill.EV_SPIT );
		OF.put( EvolvedMobs.Python.class, Skill.EV_CONSTRICT );
		OF.put( EvolvedMobs.GnollArcher.class, Skill.EV_FIRST_SHOT );
		OF.put( EvolvedMobs.FiddlerCrab.class, Skill.EV_BIG_CLAW );
		OF.put( EvolvedMobs.PredatorSlime.class, Skill.EV_SWALLOW );
		OF.put( EvolvedMobs.SkeletonWarrior.class, Skill.EV_BONE_PATCH );
		OF.put( EvolvedMobs.DM150.class, Skill.EV_CAPACITOR );
		OF.put( EvolvedMobs.GuardCaptain.class, Skill.EV_SUBDUE );
		OF.put( EvolvedMobs.GreatBat.class, Skill.EV_OVERFLOW );
		OF.put( EvolvedMobs.HighShaman.class, Skill.EV_CURSE_SPREAD );
		OF.put( EvolvedMobs.SpiderQueen.class, Skill.EV_BROOD );
		OF.put( EvolvedMobs.GnollAssassin.class, Skill.EV_MOMENTUM );
		OF.put( EvolvedMobs.JavelinCaptain.class, Skill.EV_NEXT_THROW );
		OF.put( EvolvedMobs.SteelGnoll.class, Skill.EV_OVERDRIVE );
		OF.put( EvolvedMobs.GnollLegate.class, Skill.EV_FORMATION );
		OF.put( EvolvedMobs.BloodBishop.class, Skill.EV_PRAYER );
		OF.put( EvolvedMobs.WidowSpider.class, Skill.EV_BLOODLINE );
		OF.put( EvolvedMobs.RoyalGuard.class, Skill.EV_SHIELD_COUNTER );
		OF.put( EvolvedMobs.VampireCountess.class, Skill.EV_BAT_FORM );
		OF.put( EvolvedMobs.PrismBat.class, Skill.EV_DAZZLE );
		OF.put( EvolvedMobs.CrystalHighShaman.class, Skill.EV_CRYSTAL_PRISON );
		OF.put( EvolvedMobs.ThornSpider.class, Skill.EV_THORN_BACK );
	}

	public static Skill of( Class<?> cls ){
		return OF.get( cls );
	}

	private static boolean foe( Char ch ){
		return ch != null && ch.isAlive() && ch.alignment == Char.Alignment.ENEMY;
	}

	private static boolean hurtful( Char ch ){
		for (Buff b : ch.buffs()) if (b.type == Buff.buffType.NEGATIVE) return true;
		return false;
	}

	//약화·취약·저주 가운데 하나 (놀 대주술사·수정 대주술사)
	@SuppressWarnings("unchecked")
	static void curse( Char enemy ){
		switch (Random.Int( 3 )){
			case 0: Buff.prolong( enemy, Weakness.class, Weakness.DURATION ); break;
			case 1: Buff.prolong( enemy, Vulnerable.class, Vulnerable.DURATION ); break;
			default: Buff.prolong( enemy, Hex.class, Hex.DURATION ); break;
		}
	}

	// ── 매 턴 (Bond.act)
	static void tick( Bond b, Mob m, Char enemy, boolean fighting ){
		Skill s = b.innate();
		if (s == null) return;
		switch (s){
			case EV_SPIT:   //독 뱉기: 떨어진 적에게
				if (fighting && b.ready( s ) && Dungeon.level.distance( m.pos, enemy.pos ) >= 2 && b.shootAt( m, enemy, 5, 0.7f, null, s )){
					b.use( s );
					if (enemy.isAlive()){
						TamerPartner.debuff( enemy, Poison.class, 0, m );
						Buff.prolong( enemy, Blindness.class, 3f );
					}
				}
				break;
			case EV_CAPACITOR:   //축전지: 공격하지 않은 턴마다 전하 하나
				if (!b.evActed && b.evCount < 3){
					b.evCount++;
					if (b.evCount == 3 && fighting && m.sprite != null && m.sprite.visible) m.sprite.centerEmitter().burst( SparkParticle.FACTORY, 4 );
				}
				b.evActed = false;
				break;
			case EV_MOMENTUM:   //달려들기: 이동한 직후인지
				if (m.pos != b.evPos){ b.evPos = m.pos; b.evCount = 2; }
				else if (b.evCount > 0) b.evCount--;
				break;
			case EV_PRAYER: {   //핏빛 기도: 가장 다친 아군
				if (!fighting || !b.ready( s )) break;
				Char worst = null;
				ArrayList<Char> allies = new ArrayList<>();
				allies.add( Dungeon.hero );
				allies.addAll( TamerPartner.activePartners() );
				for (Char a : allies){
					if (a == null || !a.isAlive() || a.HP <= 0 || a.HP >= a.HT * 0.7f || Dungeon.level.distance( m.pos, a.pos ) > 4) continue;
					if (worst == null || a.HP * worst.HT < worst.HP * a.HT) worst = a;
				}
				if (worst == null) break;
				TamerPartner.heal( worst, Math.max( 1, Math.round( worst.HT * 0.06f ) ) );
				if (worst.sprite != null) worst.sprite.emitter().burst( BloodParticle.BURST, 6 );
				if (worst != m && m.sprite != null && m.sprite.parent != null && worst.sprite != null
						&& (Dungeon.level.heroFOV[m.pos] || Dungeon.level.heroFOV[worst.pos])){
					Beam beam = new Beam.LightRay( m.sprite.center(), worst.sprite.center() );
					beam.hardlight( 0.85f, 0.1f, 0.15f );
					m.sprite.parent.add( beam );
				}
				b.use( s );
				b.flair( m, s, true );
				break;
			}
			case EV_BLOODLINE: {   //핏줄 잇기: 피 흘리는 적마다 (둘까지)
				if (m.HP >= m.HT) break;
				int n = 0;
				for (Mob o : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (n < 2 && foe( o ) && o.buff( Bleeding.class ) != null && Dungeon.level.distance( m.pos, o.pos ) <= 5) n++;
				}
				if (n > 0) m.HP = Math.min( m.HT, m.HP + n * Math.max( 1, Math.round( m.HT * 0.015f ) ) );
				break;
			}
			case EV_BAT_FORM:   //박쥐 떼: 위급하면 흩어졌다 모임
				if (m.HP < m.HT * 0.3f && b.ready( s )){
					b.use( s );
					Buff.prolong( m, TamerPartner.Steadfast.class, 2f );
					TamerPartner.heal( m, Math.round( m.HT * 0.25f ) );
					if (m.sprite != null) m.sprite.emitter().burst( ShadowParticle.UP, 12 );
					Sample.INSTANCE.play( Assets.Sounds.PUFF, 0.8f, 0.8f );
					b.flair( m, s, true );
				}
				break;
			default: break;
		}
	}

	// ── 공격이 적중했을 때 (onPartnerHitRaw 끝, 늘어난 피해는 다른 기술과 함께 +50%까지)
	static int onHit( Bond b, Mob m, Char enemy, int dmg, boolean melee ){
		Skill s = b.innate();
		if (s == null) return dmg;
		switch (s){
			case EV_PLAGUE:
				if (Random.Float() < 0.35f){
					TamerPartner.debuff( enemy, Poison.class, 0, m );
					b.flair( m, s, false );
				}
				break;
			case EV_CONSTRICT:
				if (enemy.buff( Roots.class ) != null) dmg += Math.round( dmg * 0.25f );
				else if (melee && Random.Float() < 0.3f && !enemy.flying){
					Buff.prolong( enemy, Roots.class, 3f );
					b.flair( m, s, true );
				}
				break;
			case EV_FIRST_SHOT:
				if (enemy.HP >= enemy.HT){
					dmg += Math.round( dmg * 0.5f );
					b.flair( m, s, true );
				}
				break;
			case EV_BIG_CLAW:
				if (++b.evCount >= 3){
					b.evCount = 0;
					dmg += Math.round( dmg * 0.5f );
					Buff.prolong( enemy, Weakness.class, 4f );
					b.flair( m, s, true );
					Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 0.8f, 0.9f );
				}
				break;
			case EV_CAPACITOR:
				if (b.evCount > 0){
					dmg += Math.round( dmg * 0.15f * b.evCount );
					if (b.evCount >= 3) b.flair( m, s, false );
				}
				b.evCount = 0;
				b.evActed = true;
				break;
			case EV_SUBDUE:
				if (hurtful( enemy )) dmg += Math.round( dmg * 0.25f );
				break;
			case EV_CURSE_SPREAD:
				if (Random.Float() < 0.4f){
					ArrayList<Mob> near = new ArrayList<>();
					for (Mob o : Dungeon.level.mobs) if (o != enemy && foe( o ) && Dungeon.level.distance( o.pos, enemy.pos ) <= 2) near.add( o );
					if (!near.isEmpty()){
						Mob o = Random.element( near );
						curse( o );
						TamerPartner.burst( o.sprite, s.tint, 6 );
						b.flair( m, s, false );
					}
				}
				break;
			case EV_MOMENTUM:
				if (b.evCount > 0){
					b.evCount = 0;
					dmg += Math.round( dmg * 0.35f );
					b.flair( m, s, false );
				}
				break;
			case EV_CRYSTAL_PRISON:
				if (b.ready( s )){
					b.use( s );
					Buff.prolong( enemy, Paralysis.class, 2f );
					TamerPartner.burst( enemy.sprite, s.tint, 10 );
					Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.6f, 1.3f );
					b.flair( m, s, true );
				}
				break;
			default: break;
		}
		return dmg;
	}

	//통째로 삼키기: 피해 상한과 따로 — 얼마 남지 않은 적을 한입에
	static int finish( Bond b, Mob m, Char enemy, int dmg, boolean melee ){
		Skill s = b.innate();
		if (s != Skill.EV_SWALLOW || !melee || enemy.HP > enemy.HT * 0.25f || !enemy.isAlive()) return dmg;
		if (Char.hasProp( enemy, Char.Property.BOSS ) || Char.hasProp( enemy, Char.Property.MINIBOSS )
				|| Char.hasProp( enemy, Char.Property.IMMOVABLE )) return dmg;
		TamerPartner.heal( m, Math.round( m.HT * 0.15f ) );
		b.flair( m, s, true );
		Sample.INSTANCE.play( Assets.Sounds.EAT, 0.8f, 0.8f );
		return Math.max( dmg, enemy.HP + enemy.shielding() );
	}

	// ── 근접 공격을 받았을 때 (afterAttack)
	static void onStruck( Bond d, Mob m, Char attacker, int dmg ){
		Skill s = d.innate();
		if (s == null || !foe( attacker ) || !Dungeon.level.adjacent( attacker.pos, m.pos )) return;
		if (s == Skill.EV_DAZZLE && Random.Float() < 0.3f){
			Buff.prolong( attacker, Blindness.class, 3f );
			if (attacker.sprite != null) attacker.sprite.flash();
			d.flair( m, s, false );
		} else if (s == Skill.EV_THORN_BACK && Random.Float() < 0.5f){
			TamerPartner.debuff( attacker, Bleeding.class, 0, m );
			d.flair( m, s, false );
		}
	}

	//방패 반격: 방패로 막아 낸 순간 바로 되받아침 (RoyalGuard)
	static void shieldCounter( Mob m, Char attacker ){
		Bond b = TamerPartner.bond( m );
		if (b == null || !b.has( Skill.EV_SHIELD_COUNTER ) || !foe( attacker ) || !Dungeon.level.adjacent( m.pos, attacker.pos )) return;
		TamerPartner.hit( attacker, Math.max( 1, Math.round( m.damageRoll() * b.dmgMul() * 0.6f ) ), m );
		if (attacker.sprite != null) attacker.sprite.flash();
		b.flair( m, Skill.EV_SHIELD_COUNTER, true );
	}

	//넘치는 피: 흡혈하고 남은 만큼 방어막 (최대 체력의 20%까지, GreatBat)
	static void overflow( Mob m, int extra ){
		Bond b = TamerPartner.bond( m );
		if (b == null || extra <= 0 || !b.has( Skill.EV_OVERFLOW )) return;
		Barrier bar = Buff.affect( m, Barrier.class );
		int room = Math.round( m.HT * 0.2f ) - bar.shielding();
		if (room > 0) bar.incShield( Math.min( room, extra ) );
	}

	// ── 받는 피해 (TamerPartner.guard)
	static int guard( Char target, Bond tb, int dmg ){
		if (dmg <= 0) return dmg;
		//비상 동력: 체력이 절반 아래로 떨어지는 순간 켜짐
		if (tb != null && tb.innate() == Skill.EV_OVERDRIVE){
			if (target.buff( Overdrive.class ) == null && target.HP - dmg < target.HT * 0.5f && tb.ready( Skill.EV_OVERDRIVE )){
				tb.use( Skill.EV_OVERDRIVE );
				Buff.prolong( target, Overdrive.class, 8f );
				tb.flair( (Mob) target, Skill.EV_OVERDRIVE, true );
				Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.1f );
			}
			if (target.buff( Overdrive.class ) != null) dmg = Math.max( 1, Math.round( dmg * 0.6f ) );
		}
		//군단의 대형: 군단장 곁 3타일의 테이머와 동료
		if (target == Dungeon.hero || tb != null){
			for (Mob p : TamerPartner.activePartners()){
				Bond pb = TamerPartner.bond( p );
				if (pb != null && pb.innate() == Skill.EV_FORMATION && p.isAlive() && Dungeon.level.distance( p.pos, target.pos ) <= 3){
					dmg = Math.max( 1, Math.round( dmg * 0.9f ) );
					break;
				}
			}
		}
		return dmg;
	}

	// ── 적이 쓰러졌을 때 (onEnemyDeath). killer = 동료가 처치했으면 그 동료
	private static boolean throwing = false;

	static void onDeath( Mob dead, Mob killer ){
		if (dead.alignment != Char.Alignment.ENEMY || Dungeon.level == null) return;
		Bond kb = TamerPartner.bond( killer );
		Skill s = kb == null ? null : kb.innate();
		if (s == Skill.EV_PLAGUE){
			boolean any = false;
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( dead.pos + n );
				if (!foe( ch )) continue;
				TamerPartner.debuff( ch, Poison.class, 0, killer );
				TamerPartner.burst( ch.sprite, s.tint, 5 );
				any = true;
			}
			if (any) kb.flair( killer, s, true );
		} else if (s == Skill.EV_BROOD){
			hatch( kb, killer, dead );
		} else if (s == Skill.EV_NEXT_THROW && !throwing){
			nextThrow( kb, killer, dead );
		}
		//뼈 덧대기: 누가 처치했든 해골 전사 곁 3타일에서 쓰러진 적의 뼈
		for (Mob p : TamerPartner.activePartners()){
			Bond pb = TamerPartner.bond( p );
			if (pb == null || pb.innate() != Skill.EV_BONE_PATCH || !p.isAlive() || Dungeon.level.distance( p.pos, dead.pos ) > 3) continue;
			Buff.affect( p, Barrier.class ).setShield( Math.max( 1, Math.round( p.HT * 0.15f ) ) );
			pb.flair( p, Skill.EV_BONE_PATCH, true );
			Sample.INSTANCE.play( Assets.Sounds.BONES, 0.5f, 1.3f );
		}
	}

	//알 슬기: 처치한 적의 자리(막혔으면 그 곁)에서 새끼 거미가 부화 (한 번에 둘까지)
	private static void hatch( Bond b, Mob queen, Mob dead ){
		int out = 0;
		for (Mob o : Dungeon.level.mobs) if (o instanceof EvolvedMobs.Spiderling && o.alignment == Char.Alignment.ALLY && o.isAlive()) out++;
		if (out >= 2) return;
		int cell = -1;
		if (Actor.findChar( dead.pos ) == null || Actor.findChar( dead.pos ) == dead) cell = dead.pos;
		if (cell < 0 || !Dungeon.level.passable[cell] || Dungeon.level.avoid[cell]){
			cell = -1;
			for (int n : PathFinder.NEIGHBOURS8){
				int c = dead.pos + n;
				if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null){ cell = c; break; }
			}
		}
		if (cell < 0) return;
		EvolvedMobs.Spiderling baby = new EvolvedMobs.Spiderling();
		baby.alignment = Char.Alignment.ALLY;
		float f = b.dmgMul() * 0.35f;
		baby.min = Math.max( 1, Math.round( 11 * f ) );
		baby.max = Math.max( baby.min + 1, Math.round( 22 * f ) );
		baby.acc = queen.attackSkill( null ) + b.accBonus();
		baby.HT = baby.HP = Math.max( 6, Math.round( queen.HT * 0.25f ) );
		baby.state = baby.HUNTING;
		baby.pos = cell;
		GameScene.add( baby, 1f );
		Buff.affect( baby, TamerPartner.Minion.class ).set( 15 );
		CellEmitter.get( cell ).burst( Speck.factory( Speck.WOOL ), 4 );
		b.flair( queen, Skill.EV_BROOD, true );
	}

	//창이 날아갈 길에 다른 캐릭터나 벽이 없는지 (방금 쓰러진 적은 비켜 준 셈)
	private static boolean clear( Mob from, Mob to, Mob dead ){
		Ballistica b = new Ballistica( from.pos, to.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
		if (b.collisionPos != to.pos) return false;
		for (int i = 1; i < b.dist; i++){
			Char ch = Actor.findChar( b.path.get( i ) );
			if (ch != null && ch != dead) return false;
		}
		return true;
	}

	//이어 던지기: 보이는 가장 가까운 적에게 창을 한 자루 더 (이 창으로는 이어지지 않음)
	private static void nextThrow( Bond b, Mob m, Mob dead ){
		Mob best = null;
		for (Mob o : Dungeon.level.mobs){
			if (o == dead || !foe( o ) || m.fieldOfView == null || !m.fieldOfView[o.pos]) continue;
			int d = Dungeon.level.distance( m.pos, o.pos );
			if (d > 6 || !clear( m, o, dead )) continue;
			if (best == null || d < Dungeon.level.distance( m.pos, best.pos )) best = o;
		}
		if (best == null) return;
		if (m.sprite != null && m.sprite.parent != null && best.sprite != null){
			((MissileSprite) m.sprite.parent.recycle( MissileSprite.class )).reset( m.sprite, best.pos, new Javelin(), null );
		}
		throwing = true;
		try {
			TamerPartner.hit( best, Math.max( 1, Math.round( m.damageRoll() * b.dmgMul() * 0.8f ) ), m );
		} finally {
			throwing = false;
		}
		if (best.sprite != null) best.sprite.flash();
		Sample.INSTANCE.play( Assets.Sounds.HIT_STAB, 0.8f, 1.1f );
		b.flair( m, Skill.EV_NEXT_THROW, true );
	}

	public static class Overdrive extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0xFF9A3A ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (8f - visualcooldown()) / 8f ); }
		@Override public String name(){ return Messages.get( TamerPartner.class, "overdrive_name" ); }
		@Override public String desc(){ return Messages.get( TamerPartner.class, "overdrive_desc", dispTurns() ); }
	}
}
