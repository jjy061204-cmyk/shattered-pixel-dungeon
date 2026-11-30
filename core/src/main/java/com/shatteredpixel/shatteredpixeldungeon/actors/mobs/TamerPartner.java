/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머의 동료 몬스터
 *  - 쓰러뜨린 적은 잠깐 '쓰러진 기운'으로 남고, 테이밍 캡슐을 던져 잡을 수 있음
 *  - 잡힌 몬스터는 원래 모습·고유 능력을 그대로 지니고, 레벨(층이 깊을수록 높음)에 따라 능력치가 정해짐
 *  - 함께 싸워 경험치를 얻어 레벨이 오르고, 오를 때마다 훈련 점수로 기술을 배움. 희귀 몬스터는 전용 기술을 지님
 *  - 쓰러지면 죽지 않고 캡슐로 돌아가 쉼
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.Chasm;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.HashMap;

public class TamerPartner {

	public static final int MAX_LEVEL = 30;
	//동료의 근접 공격 피해를 Char.attack 에서 이미 키웠는지 (간접 피해와 겹쳐 키우지 않게)
	public static boolean MELEE = false;

	// ───────────────────────── 기술 ─────────────────────────

	public enum Skill {
		//가르칠 수 있는 기술 (배울 수 있는 레벨, 드는 훈련 점수)
		TACKLE(1, 1), HARDEN(1, 1), AGILITY(3, 1), FOCUS(5, 2), FANG(6, 2), HOWL(8, 2),
		RECOVER(10, 2), CHARGE(12, 3), THORNS(14, 2), DRAIN(16, 3), FRENZY(18, 3), QUAKE(20, 4),
		//희귀 몬스터 전용 기술 (잡을 때부터 지니고 있고 가르칠 수 없음)
		BLOOD_FANG, IRON_HIDE, ACID_BODY, SHADOW_HAND, EXILE_WILL, FLURRY, CORRODE, CHAOS_TOUCH, BLOOD_KISS, COMMAND, CHAMPION;

		public final int minLevel, cost;
		public final boolean exclusive;

		Skill( int minLevel, int cost ){
			this.minLevel = minLevel; this.cost = cost; this.exclusive = false;
		}
		Skill(){
			this.minLevel = 0; this.cost = 0; this.exclusive = true;
		}

		public String title(){
			return Messages.get( TamerPartner.class, "skill_" + name().toLowerCase() );
		}
		public String desc(){
			return Messages.get( TamerPartner.class, "skill_" + name().toLowerCase() + "_desc" );
		}

		public static ArrayList<Skill> teachable(){
			ArrayList<Skill> out = new ArrayList<>();
			for (Skill s : values()) if (!s.exclusive) out.add( s );
			return out;
		}
	}

	//희귀 몬스터 → 전용 기술
	private static final HashMap<Class<? extends Mob>, Skill> EXCLUSIVE = new HashMap<>();
	static {
		EXCLUSIVE.put( Albino.class, Skill.BLOOD_FANG );
		EXCLUSIVE.put( GnollExile.class, Skill.EXILE_WILL );
		EXCLUSIVE.put( HermitCrab.class, Skill.IRON_HIDE );
		EXCLUSIVE.put( CausticSlime.class, Skill.ACID_BODY );
		EXCLUSIVE.put( Bandit.class, Skill.SHADOW_HAND );
		EXCLUSIVE.put( ArmoredBrute.class, Skill.IRON_HIDE );
		EXCLUSIVE.put( CrystalVeinMobs.CrystalArmoredBrute.class, Skill.IRON_HIDE );
		EXCLUSIVE.put( DM201.class, Skill.CORRODE );
		EXCLUSIVE.put( CrystalVeinMobs.CrystalDM201.class, Skill.CORRODE );
		EXCLUSIVE.put( Senior.class, Skill.FLURRY );
		EXCLUSIVE.put( Elemental.ChaosElemental.class, Skill.CHAOS_TOUCH );
		EXCLUSIVE.put( Acidic.class, Skill.ACID_BODY );
		EXCLUSIVE.put( VampireBride.class, Skill.BLOOD_KISS );
		EXCLUSIVE.put( GnollCenturion.class, Skill.COMMAND );
	}

	//잡을 수 없는 몬스터 (나뉘거나, 물에서만 살거나, 숨어 있거나, 동료를 깨우거나 부르는 몬스터)
	private static final Class<?>[] UNTAMABLE = { Swarm.class, Piranha.class, Mimic.class, Wraith.class, Bee.class,
			Necromancer.class, Ghoul.class, GhoulGnoll.class, Statue.class };

	public static boolean tamable( Mob m ){
		if (m == null || m.alignment != Char.Alignment.ENEMY) return false;
		if (Char.hasProp( m, Char.Property.BOSS ) || Char.hasProp( m, Char.Property.MINIBOSS )
				|| Char.hasProp( m, Char.Property.BOSS_MINION ) || Char.hasProp( m, Char.Property.IMMOVABLE )) return false;
		if (m.EXP <= 0 || m.maxLvl <= 0) return false;
		for (Class<?> c : UNTAMABLE) if (c.isInstance( m )) return false;
		return true;
	}

	public static boolean isRare( Class<?> cls ){
		return EXCLUSIVE.containsKey( cls );
	}

	// ───────────────────────── 능력치 ─────────────────────────

	//레벨(=깊이)별 몬스터의 평균 체력·피해 곡선 (원작 몬스터 수치에 맞춤)
	static float hpCurve( float d ){ return 6f + 3.5f * d + 0.1f * d * d; }
	static float dmgCurve( float d ){ return 2f + 1.25f * d; }

	//그 몬스터가 원래 나오는 깊이 (원작 등장 순서, 없으면 경험치 상한으로 어림)
	public static int nativeLevel( Mob m ){
		int d = MobSpawner.firstDepth( m.getClass() );
		if (d <= 0) d = m.maxLvl - 4;
		return Math.max( 1, Math.min( 26, d ) );
	}

	//층이 깊을수록 높은 레벨 (같은 층에서도 한두 레벨 차이)
	public static int wildLevel( int depth ){
		return Math.max( 1, Math.min( MAX_LEVEL, depth + Random.IntRange( -1, 1 ) ) );
	}

	public static int expToLevel( int level ){
		return 5 + 5 * level;
	}

	//기술 칸: 처음 1칸, 레벨 10·20에 1칸씩
	public static int skillSlots( int level ){
		return 1 + (level >= 10 ? 1 : 0) + (level >= 20 ? 1 : 0);
	}

	// ───────────────────────── 동료의 유대 (동료 몬스터에 붙음) ─────────────────────────

	public static class Bond extends Buff {

		{
			type = buffType.POSITIVE;
			revivePersists = true;
		}

		public int uid;
		public int level = 1, exp = 0, tp = 0;
		public int nativeLvl = 1, baseHT = 10;
		public ArrayList<Skill> skills = new ArrayList<>();
		public Skill exclusive = null;

		int cdTackle, cdHowl, cdRecover, cdCharge, cdQuake;
		boolean tackleReady = true;
		int regen;

		@Override
		public boolean attachTo( Char target ){
			if (super.attachTo( target )){
				if (target instanceof Mob){
					Mob m = (Mob) target;
					m.WANDERING = m.partnerFollowing();
					if (m.state != m.SLEEPING && m.state != m.HUNTING && m.state != m.FLEEING) m.state = m.WANDERING;
					m.alignment = Char.Alignment.ALLY;
					m.intelligentAlly = true;
					m.EXP = 0;
					m.lootChance = 0;
				}
				return true;
			}
			return false;
		}

		public boolean has( Skill s ){
			return exclusive == s || skills.contains( s );
		}

		float capsuleBonus(){
			TamingCapsule c = TamingCapsule.get();
			return 1f + 0.05f * (c == null ? 0 : c.level());
		}

		public int computeHT(){
			return Math.max( 4, Math.round( baseHT * hpCurve( level ) / hpCurve( nativeLvl ) * capsuleBonus() ) );
		}

		public float dmgMul(){
			float f = dmgCurve( level ) / dmgCurve( nativeLvl ) * capsuleBonus();
			if (has( Skill.FRENZY ) && target != null && target.HP * 2 < target.HT) f *= 1.35f;
			if (has( Skill.COMMAND )) f *= 1.15f;
			return f;
		}

		public int accBonus(){
			int b = Math.round( 1.3f * (level - nativeLvl) );
			if (has( Skill.FOCUS )) b += 3 + level / 3;
			return b;
		}

		public int evaBonus(){
			int b = Math.round( 1.1f * (level - nativeLvl) );
			if (has( Skill.AGILITY )) b += 3 + level / 3;
			if (has( Skill.SHADOW_HAND )) b += 2 + level / 5;
			return b;
		}

		public int drBonus(){
			int b = Math.max( 0, Math.round( 0.5f * (level - nativeLvl) ) );
			if (has( Skill.HARDEN )) b += 2 + level / 4;
			if (has( Skill.IRON_HIDE )) b += 2 + level / 3;
			return b;
		}

		//최대 체력이 바뀌면 잃은 체력만큼은 그대로 둠
		public void refreshHT(){
			if (target == null) return;
			int lost = target.HT - target.HP;
			target.HT = computeHT();
			target.HP = Math.max( target.HP > 0 ? 1 : 0, Math.min( target.HT, target.HT - lost ) );
		}

		public void gainExp( int amount ){
			if (amount <= 0 || level >= MAX_LEVEL) return;
			exp += amount;
			boolean up = false;
			while (level < MAX_LEVEL && exp >= expToLevel( level )){
				exp -= expToLevel( level );
				level++;
				tp++;
				up = true;
			}
			if (level >= MAX_LEVEL) exp = 0;
			if (up){
				refreshHT();
				if (target != null) target.HP = Math.min( target.HT, target.HP + target.HT / 5 );
				if (target != null && target.sprite != null){
					target.sprite.showStatus( CharSprite.POSITIVE, Messages.get( TamerPartner.class, "level_up_short", level ) );
					target.sprite.emitter().burst( Speck.factory( Speck.STAR ), 6 );
				}
				GLog.p( Messages.get( TamerPartner.class, "level_up", target == null ? "" : target.name(), level ) );
				if (skills.size() < skillSlots( level ) || tp > 0) {
					GLog.i( Messages.get( TamerPartner.class, "can_learn" ) );
				}
			}
		}

		@Override
		public boolean act(){
			if (cdTackle > 0 && --cdTackle == 0) tackleReady = true;
			if (cdHowl > 0) cdHowl--;
			if (cdRecover > 0) cdRecover--;
			if (cdCharge > 0) cdCharge--;
			if (cdQuake > 0) cdQuake--;

			if (target instanceof Mob && target.isAlive() && target.HP > 0){
				Mob m = (Mob) target;
				//추방자의 결의: 조금씩 체력을 되찾음
				if (has( Skill.EXILE_WILL ) && target.HP < target.HT && ++regen >= 2){
					regen = 0;
					target.HP = Math.min( target.HT, target.HP + 1 + target.HT / 50 );
				}
				//숨 고르기: 체력이 40% 밑이면 크게 회복
				if (has( Skill.RECOVER ) && cdRecover <= 0 && target.HP * 10 < target.HT * 4){
					int heal = Math.round( target.HT * 0.35f );
					target.HP = Math.min( target.HT, target.HP + heal );
					if (target.sprite != null){
						target.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 4 );
						target.sprite.showStatus( CharSprite.POSITIVE, Messages.get( TamerPartner.class, "fx_recover" ) );
					}
					cdRecover = 30;
				}
				Char enemy = m.enemy;
				boolean fighting = m.state == m.HUNTING && enemy != null && enemy.isAlive() && enemy.alignment == Char.Alignment.ENEMY;
				//위협의 포효: 3칸 안의 적을 약하게
				if (fighting && has( Skill.HOWL ) && cdHowl <= 0 && Dungeon.level.distance( m.pos, enemy.pos ) <= 3){
					for (Mob e : Dungeon.level.mobs.toArray( new Mob[0] )){
						if (e.alignment == Char.Alignment.ENEMY && Dungeon.level.distance( m.pos, e.pos ) <= 3){
							Buff.prolong( e, Weakness.class, 6f );
						}
					}
					if (m.sprite != null){
						m.sprite.showStatus( CharSprite.WARNING, Messages.get( TamerPartner.class, "fx_howl" ) );
						m.sprite.emitter().burst( Speck.factory( Speck.SCREAM ), 3 );
					}
					Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.6f, 1.3f );
					cdHowl = 20;
				}
				//돌진: 2~4칸 떨어진 적에게 곧장 달려들어 들이받음
				if (fighting && has( Skill.CHARGE ) && cdCharge <= 0){
					int dist = Dungeon.level.distance( m.pos, enemy.pos );
					if (dist >= 2 && dist <= 4 && !m.rooted){
						Ballistica path = new Ballistica( m.pos, enemy.pos, Ballistica.PROJECTILE );
						if (path.collisionPos == enemy.pos && path.dist >= 2){
							int dest = path.path.get( path.dist - 1 );
							if (Actor.findChar( dest ) == null && Dungeon.level.passable[dest] && !Dungeon.level.avoid[dest]){
								int from = m.pos;
								m.pos = dest;
								Dungeon.level.occupyCell( m );
								if (m.sprite != null) m.sprite.move( from, dest );
								int dmg = Math.round( m.damageRoll() * dmgMul() * 1.3f );
								enemy.damage( dmg, m );
								if (enemy.sprite != null) enemy.sprite.flash();
								if (m.sprite != null) m.sprite.showStatus( CharSprite.WARNING, Messages.get( TamerPartner.class, "fx_charge" ) );
								Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f );
								cdCharge = 12;
							}
						}
					}
				}
				//대지 울리기: 곁의 적을 모두 치고 잠깐 얼어붙게
				if (fighting && has( Skill.QUAKE ) && cdQuake <= 0){
					boolean any = false;
					for (int n : PathFinder.NEIGHBOURS8){
						Char ch = Actor.findChar( m.pos + n );
						if (ch != null && ch.alignment == Char.Alignment.ENEMY){
							any = true;
							ch.damage( Math.round( (level / 2 + Random.NormalIntRange( 1, level )) * capsuleBonus() ), m );
							if (ch.isAlive()) Buff.prolong( ch, Paralysis.class, 1f );
						}
					}
					if (any){
						CellEmitter.get( m.pos ).burst( Speck.factory( Speck.ROCK ), 8 );
						if (Dungeon.level.heroFOV[m.pos]) PixelScene.shake( 1, 0.3f );
						Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f );
						cdQuake = 18;
					}
				}
			}
			spend( TICK );
			return true;
		}

		@Override
		public String name(){
			return Messages.get( TamerPartner.class, "bond_name" );
		}

		@Override
		public String desc(){
			return Messages.get( TamerPartner.class, "bond_desc", level );
		}

		private static final String UID = "uid", LEVEL = "level", EXP = "exp", TP = "tp", NATIVE = "native", BASE_HT = "base_ht",
				SKILLS = "skills", EXCL = "exclusive", CDS = "cds", TACKLE = "tackle_ready";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( UID, uid );
			bundle.put( LEVEL, level );
			bundle.put( EXP, exp );
			bundle.put( TP, tp );
			bundle.put( NATIVE, nativeLvl );
			bundle.put( BASE_HT, baseHT );
			String[] s = new String[skills.size()];
			for (int i = 0; i < s.length; i++) s[i] = skills.get( i ).name();
			bundle.put( SKILLS, s );
			if (exclusive != null) bundle.put( EXCL, exclusive.name() );
			bundle.put( CDS, new int[]{ cdTackle, cdHowl, cdRecover, cdCharge, cdQuake, regen } );
			bundle.put( TACKLE, tackleReady );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			uid = bundle.getInt( UID );
			level = bundle.getInt( LEVEL );
			exp = bundle.getInt( EXP );
			tp = bundle.getInt( TP );
			nativeLvl = bundle.getInt( NATIVE );
			baseHT = bundle.getInt( BASE_HT );
			skills.clear();
			if (bundle.contains( SKILLS )){
				for (String n : bundle.getStringArray( SKILLS )){
					try { skills.add( Skill.valueOf( n ) ); } catch (Exception ignored){}
				}
			}
			exclusive = null;
			if (bundle.contains( EXCL )){
				try { exclusive = Skill.valueOf( bundle.getString( EXCL ) ); } catch (Exception ignored){}
			}
			if (bundle.contains( CDS )){
				int[] c = bundle.getIntArray( CDS );
				cdTackle = c[0]; cdHowl = c[1]; cdRecover = c[2]; cdCharge = c[3]; cdQuake = c[4]; regen = c[5];
			}
			tackleReady = bundle.getBoolean( TACKLE );
		}
	}

	public static Bond bond( Char c ){
		return c instanceof Mob ? c.buff( Bond.class ) : null;
	}

	public static Mob activePartner(){
		if (Dungeon.level == null) return null;
		for (Mob m : Dungeon.level.mobs){
			if (m.buff( Bond.class ) != null && m.isAlive()) return m;
		}
		return null;
	}

	//새 동료 만들기 (잡을 때)
	public static Mob create( Class<? extends Mob> cls, int level, int uid, Class<? extends ChampionEnemy> champion ){
		Mob m = Reflection.newInstance( cls );
		if (m == null) return null;
		Bond b = new Bond();
		b.uid = uid;
		b.level = level;
		b.nativeLvl = nativeLevel( m );
		b.baseHT = Math.max( 1, m.HT );
		b.tp = 1 + level / 4;
		b.exclusive = EXCLUSIVE.get( cls );
		if (champion != null){
			b.exclusive = Skill.CHAMPION;
			Buff.affect( m, champion );
		}
		b.attachTo( m );
		m.HT = b.computeHT();
		m.HP = m.HT;
		m.state = m.WANDERING;
		return m;
	}

	// ───────────────────────── Char·Mob 에서 부르는 갈고리 ─────────────────────────

	public static float accuracy( Char attacker, float acu ){
		Bond b = bond( attacker );
		return b == null ? acu : Math.max( 1, acu + b.accBonus() );
	}

	public static float evasion( Char defender, float def ){
		Bond b = bond( defender );
		return b == null ? def : Math.max( 0, def + b.evaBonus() );
	}

	public static int bonusDR( Char defender ){
		Bond b = bond( defender );
		if (b == null) return 0;
		int max = b.drBonus();
		return max <= 0 ? 0 : Random.NormalIntRange( 0, max );
	}

	public static float meleeFactor( Char attacker, Char enemy ){
		Bond b = bond( attacker );
		if (b != null){
			float f = b.dmgMul();
			if (b.has( Skill.TACKLE ) && b.tackleReady) f *= 1.6f;
			return f;
		}
		//놀 백부장 동료가 곁에 있으면 테이머도 힘이 남
		if (attacker == Dungeon.hero){
			Mob p = activePartner();
			Bond pb = bond( p );
			if (pb != null && pb.has( Skill.COMMAND ) && Dungeon.level.distance( p.pos, attacker.pos ) <= 3) return 1.1f;
		}
		return 1f;
	}

	//근접 공격이 맞은 뒤 (공격자·방어자 어느 쪽이 동료든)
	public static int afterAttack( Char attacker, Char enemy, int dmg ){
		Bond b = bond( attacker );
		if (b != null && enemy.alignment != attacker.alignment){
			int lvl = b.level;
			if (b.has( Skill.TACKLE ) && b.tackleReady){
				b.tackleReady = false;
				b.cdTackle = 6;
				if (enemy.isAlive() && !Char.hasProp( enemy, Char.Property.IMMOVABLE )){
					Ballistica knock = new Ballistica( enemy.pos, enemy.pos + (enemy.pos - attacker.pos), Ballistica.MAGIC_BOLT );
					WandOfBlastWave.throwChar( enemy, knock, 1, false, true, attacker );
				}
			}
			if (b.has( Skill.FANG ) && Random.Int( 10 ) < 3) Buff.affect( enemy, Bleeding.class ).set( 2 + lvl / 3f );
			if (b.has( Skill.BLOOD_FANG )){
				Buff.affect( enemy, Bleeding.class ).set( 2 + lvl / 3f );
				heal( attacker, dmg / 4 );
			}
			if (b.has( Skill.ACID_BODY )) Buff.affect( enemy, Ooze.class ).set( Ooze.DURATION );
			if (b.has( Skill.SHADOW_HAND ) && Random.Int( 10 ) < 3){
				Buff.prolong( enemy, Blindness.class, 2f );
				Buff.prolong( enemy, Cripple.class, 3f );
			}
			if (b.has( Skill.CORRODE )) Buff.affect( enemy, Corrosion.class ).set( 2f, 1 + lvl / 4 );
			if (b.has( Skill.CHAOS_TOUCH ) && Random.Int( 3 ) == 0){
				switch (Random.Int( 3 )){
					case 0: Buff.affect( enemy, Burning.class ).reignite( enemy, 3f ); break;
					case 1: Buff.prolong( enemy, Chill.class, 3f ); break;
					default: dmg += Math.round( dmg * 0.5f );
						if (enemy.sprite != null) enemy.sprite.flash();
						break;
				}
			}
			if (b.has( Skill.FLURRY ) && Random.Int( 100 ) < 35) dmg += Math.round( dmg * 0.6f );
			if (b.has( Skill.DRAIN )) heal( attacker, Math.round( dmg * 0.15f ) );
			if (b.has( Skill.BLOOD_KISS ) && Dungeon.hero.isAlive()) heal( Dungeon.hero, Math.round( dmg * 0.1f ) );
		}
		Bond d = bond( enemy );
		if (d != null && attacker.alignment != enemy.alignment){
			if (d.has( Skill.IRON_HIDE )) dmg = Math.round( dmg * 0.85f );
			if (d.has( Skill.THORNS ) && dmg > 0 && attacker.isAlive() && Dungeon.level.adjacent( attacker.pos, enemy.pos )){
				attacker.damage( Math.max( 1, dmg / 4 ), enemy );
			}
			if (d.has( Skill.ACID_BODY ) && attacker.isAlive() && Dungeon.level.adjacent( attacker.pos, enemy.pos )){
				Buff.affect( attacker, Ooze.class ).set( Ooze.DURATION );
			}
		}
		return dmg;
	}

	private static void heal( Char ch, int amount ){
		if (amount <= 0 || !ch.isAlive()) return;
		ch.HP = Math.min( ch.HT, ch.HP + amount );
		if (ch.sprite != null) ch.sprite.showStatus( CharSprite.POSITIVE, Integer.toString( amount ) );
	}

	//동료가 행동하는 중(빔·폭발 등)에 영웅·다른 아군이 다치지 않게
	public static boolean blockFriendlyFire( Char target, Object src ){
		Actor cur = Actor.currentActor();
		if (!(cur instanceof Mob) || cur == target || ((Mob) cur).buff( Bond.class ) == null) return false;
		if (target.alignment != Char.Alignment.ALLY) return false;
		if (src instanceof Char && ((Char) src).alignment == Char.Alignment.ENEMY) return false;
		return true;
	}

	//동료의 원거리 기술·마법 피해도 레벨에 맞게 키움 (근접은 Char.attack 에서 이미 키움)
	public static int scaleIndirect( Char target, int dmg, Object src ){
		if (MELEE || target.alignment != Char.Alignment.ENEMY) return dmg;
		Actor cur = Actor.currentActor();
		Bond b = cur instanceof Mob ? ((Mob) cur).buff( Bond.class ) : null;
		if (b == null) return dmg;
		if (src instanceof Char && src != cur) return dmg;
		return Math.round( dmg * b.dmgMul() );
	}

	//동료가 쓰러지면 죽지 않고 캡슐로 돌아감
	public static boolean faint( Mob m, Object cause ){
		Bond b = m.buff( Bond.class );
		if (b == null) return false;
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return false;
		m.HP = 0;
		if (m.sprite != null && Dungeon.level.heroFOV[m.pos]){
			CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 6 );
		}
		GLog.w( Messages.get( TamerPartner.class, "fainted", m.name() ) );
		Sample.INSTANCE.play( Assets.Sounds.DEGRADE, 0.7f, 1.2f );
		cap.stow( m );
		return true;
	}

	//쓰러진 적이 '쓰러진 기운'으로 남음 (테이머가 캡슐을 지녔을 때)
	public static void onEnemyDeath( Mob m, Object cause ){
		if (cause == Chasm.class || Dungeon.hero == null || !Dungeon.hero.isAlive()) return;
		if (TamingCapsule.get() == null || !tamable( m )) return;
		if (m.getClass() == null || Reflection.newInstance( m.getClass() ) == null) return;
		Class<? extends ChampionEnemy> champ = null;
		for (ChampionEnemy c : m.buffs( ChampionEnemy.class )){ champ = c.getClass(); break; }
		Remnants.add( m, champ );
	}

	//적을 쓰러뜨리면 나와 있는 동료도 경험치를 얻음
	public static void shareExp( Mob killed ){
		if (killed.EXP <= 0) return;
		Mob p = activePartner();
		Bond b = bond( p );
		if (b == null || b.level > killed.maxLvl + 2) return;
		b.gainExp( killed.EXP );
	}

	// ───────────────────────── 쓰러진 기운 (영웅에 붙어 층마다 관리) ─────────────────────────

	public static class Remnants extends Buff {

		{
			revivePersists = true;
		}

		public static class Entry {
			public int cell, level, left;
			public String cls, champ;
			public boolean rare;
			Image ghost;
		}

		public final ArrayList<Entry> list = new ArrayList<>();
		int depth = -1, branch = -1;

		public static Remnants get(){
			if (Dungeon.hero == null) return null;
			return Buff.affect( Dungeon.hero, Remnants.class );
		}

		public static void add( Mob m, Class<? extends ChampionEnemy> champ ){
			Remnants r = get();
			if (r == null) return;
			r.checkFloor();
			for (Entry e : r.list.toArray( new Entry[0] )){
				if (e.cell == m.pos) r.remove( e );
			}
			Entry e = new Entry();
			e.cell = m.pos;
			e.cls = m.getClass().getName();
			e.level = wildLevel( Dungeon.depth );
			e.left = 6;
			e.rare = isRare( m.getClass() ) || champ != null;
			e.champ = champ == null ? null : champ.getName();
			r.list.add( e );
			r.showGhost( e );
			if (Dungeon.level.heroFOV[m.pos]){
				GLog.i( Messages.get( TamerPartner.class, e.rare ? "remnant_rare" : "remnant", m.name() ) );
			}
		}

		void checkFloor(){
			if (depth != Dungeon.depth || branch != Dungeon.branch){
				for (Entry e : list) hideGhost( e );
				list.clear();
				depth = Dungeon.depth;
				branch = Dungeon.branch;
			}
		}

		public Entry at( int cell ){
			checkFloor();
			for (Entry e : list) if (e.cell == cell) return e;
			return null;
		}

		public boolean anyVisible(){
			checkFloor();
			for (Entry e : list) if (Dungeon.level.heroFOV[e.cell]) return true;
			return false;
		}

		public void remove( Entry e ){
			hideGhost( e );
			list.remove( e );
		}

		void showGhost( Entry e ){
			if (e.ghost != null || !(Game.scene() instanceof GameScene)) return;
			try {
				Mob m = (Mob) Reflection.newInstance( Class.forName( e.cls ) );
				if (m == null) return;
				CharSprite s = m.sprite();
				s.idle();
				Ghost g = new Ghost( s, e.cell, e.rare );
				e.ghost = g;
				GameScene.effect( g );
			} catch (Exception ignored){}
		}

		void hideGhost( Entry e ){
			if (e.ghost instanceof Ghost) ((Ghost) e.ghost).fadeOut();
			else if (e.ghost != null) e.ghost.killAndErase();
			e.ghost = null;
		}

		@Override
		public boolean act(){
			checkFloor();
			for (Entry e : list.toArray( new Entry[0] )){
				if (e.ghost == null) showGhost( e );
				if (--e.left <= 0) remove( e );
			}
			//캡슐 안의 동료는 쉬면서 체력을 되찾음
			TamingCapsule cap = TamingCapsule.get();
			if (cap != null) cap.restTick();
			spend( TICK );
			return true;
		}

		private static final String CELLS = "cells", LEVELS = "levels", LEFTS = "lefts", CLASSES = "classes", CHAMPS = "champs",
				RARES = "rares", DEPTH = "depth", BRANCH = "branch";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			int n = list.size();
			int[] cells = new int[n], levels = new int[n], lefts = new int[n];
			String[] classes = new String[n], champs = new String[n];
			boolean[] rares = new boolean[n];
			for (int i = 0; i < n; i++){
				Entry e = list.get( i );
				cells[i] = e.cell; levels[i] = e.level; lefts[i] = e.left; classes[i] = e.cls; champs[i] = e.champ == null ? "" : e.champ; rares[i] = e.rare;
			}
			bundle.put( CELLS, cells ); bundle.put( LEVELS, levels ); bundle.put( LEFTS, lefts );
			bundle.put( CLASSES, classes ); bundle.put( CHAMPS, champs ); bundle.put( RARES, rares );
			bundle.put( DEPTH, depth ); bundle.put( BRANCH, branch );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			list.clear();
			if (bundle.contains( CELLS )){
				int[] cells = bundle.getIntArray( CELLS ), levels = bundle.getIntArray( LEVELS ), lefts = bundle.getIntArray( LEFTS );
				String[] classes = bundle.getStringArray( CLASSES ), champs = bundle.getStringArray( CHAMPS );
				boolean[] rares = bundle.getBooleanArray( RARES );
				for (int i = 0; i < cells.length; i++){
					Entry e = new Entry();
					e.cell = cells[i]; e.level = levels[i]; e.left = lefts[i]; e.cls = classes[i];
					e.champ = champs[i].isEmpty() ? null : champs[i]; e.rare = rares[i];
					list.add( e );
				}
			}
			depth = bundle.getInt( DEPTH );
			branch = bundle.getInt( BRANCH );
		}
	}

	//쓰러진 기운: 몬스터 모습이 희미하게 남아 일렁임 (희귀하면 금빛)
	public static class Ghost extends Image {

		private float time = Random.Float( 6f );
		private boolean fading = false;
		private final float baseY;

		public Ghost( Image src, int cell, boolean rare ){
			super( src );
			int w = Dungeon.level.width();
			x = (cell % w) * DungeonTilemap.SIZE + (DungeonTilemap.SIZE - width) / 2f;
			y = baseY = (cell / w) * DungeonTilemap.SIZE + DungeonTilemap.SIZE - height;
			if (rare) hardlight( 1f, 0.85f, 0.4f );
			else hardlight( 0.65f, 0.85f, 1f );
			alpha( 0.55f );
		}

		public void fadeOut(){
			fading = true;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			if (fading){
				alpha( alpha() - Game.elapsed * 2f );
				y -= Game.elapsed * 6f;
				if (alpha() <= 0) killAndErase();
				return;
			}
			alpha( 0.4f + 0.18f * (float) Math.sin( time * 3f ) );
			y = baseY - 1f - (float) Math.sin( time * 2f );
			int cell = (int) ((baseY + height) / DungeonTilemap.SIZE - 1) * Dungeon.level.width() + (int) ((x + width / 2f) / DungeonTilemap.SIZE);
			visible = cell >= 0 && cell < Dungeon.level.length() && Dungeon.level.heroFOV[cell];
		}
	}
}
