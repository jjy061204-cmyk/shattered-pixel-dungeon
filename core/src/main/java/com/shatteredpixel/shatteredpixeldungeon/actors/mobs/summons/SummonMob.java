/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사의 소환수 84종 (1~5성, 원작에 없는 몬스터) — 소환 주문서로만 나오고 늘 소환사의 편 (TamerPartner 동료와 같은 틀)
 *  그림: sprites/summons/*.png (tools/art-src/summoner/make.py + tier1~5.py), SummonSprite
 *  능력치: 별(종의 등급)마다 1레벨 기준 체력·공격·명중·회피·방어가 정해지고(setup), 종마다 배율·특성.
 *  성장은 테이머 동료와 같음 (레벨 곡선 + 캡슐 강화 + 별 배율 TamerPartner.Bond.stars)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public abstract class SummonMob extends Mob {

	public enum Trait { NONE, SOFT, CHILL, BURN, WEAKEN, QUICK, HEAL_HERO, CRIPPLE, BLEED, PACK, THORNS, REGEN, STUN,
		BERSERK, HEAVY, SMASH, DAZE, DOUBLE, BLIND, HEAL_ALL, SLAYER, POISON, ROOT, TERROR }

	public int tier = 1;
	//5성 전설 대사 (LegendVoice) — 저장하지 않는 잠깐의 상태
	public int voiceCd = 0, heroLowCd = 0, bossSaid = -1, idleTurns = 0;
	public TamerPartner.Kind kind = TamerPartner.Kind.MELEE;
	public Trait trait = Trait.NONE;
	public int bolt = -1;          //원거리·지원형의 탄 (MagicMissile), -1이면 근접만
	protected int dmgMin, dmgMax, acc, eva, drMax;
	//종의 체력 배율 (setup의 hpMul) — 소환수 최대 체력 계산(TamerPartner.Bond.computeHT)
	public float hpMul = 1f;
	public int baseDR(){ return drMax; }
	protected float spd = 1f;      //종마다 이동 속도 배율
	private int tick = 0;
	//전용 평타를 센 횟수 (SummonSignature, 저장하지 않음)
	int basicHits = 0;
	//기술 이펙트가 겹치지 않게: 마지막으로 보인 때 (SummonSignature.skillFx)
	int fxHit = -1;
	final java.util.HashMap<TamerPartner.Skill, Integer> fxLast = new java.util.HashMap<>();

	//중거리형: 이 칸 안이면 원거리 공격(피해 90%), 붙으면 전용 근접 공격(피해 115%)
	public static final int MID_RANGE = 4;
	public static final float MID_FAR = 0.9f, MID_NEAR = 1.15f;
	public boolean mid(){ return kind == TamerPartner.Kind.MID; }

	{
		EXP = 1;
		maxLvl = 5;           //원래 나오는 깊이 1로 셈 (TamerPartner.nativeLevel = maxLvl - 4)
		lootChance = 0;
	}

	//별(종의 등급)마다 1레벨 기준 능력치 × 종 배율
	protected void setup( int tier, TamerPartner.Kind kind, float hpMul, float dmgMul, int drPlus, int accPlus, int evaPlus ){
		this.tier = tier;
		this.kind = kind;
		this.hpMul = hpMul;
		//12-22 너프: 레벨이 오르면 테이머 동료처럼 크게 자라므로 1레벨 바탕은 별 차이를 작게
		int[] HT_ = { 9, 10, 11, 12, 13 }, MIN = { 1, 1, 1, 2, 2 }, MAX = { 3, 3, 4, 4, 5 },
				ACC = { 8, 9, 10, 11, 12 }, EVA = { 3, 4, 5, 6, 7 }, DR = { 0, 1, 1, 1, 2 };
		int i = Math.max( 0, Math.min( 4, tier - 1 ) );
		HP = HT = Math.max( 4, Math.round( HT_[i] * hpMul ) );
		dmgMin = Math.max( 1, Math.round( MIN[i] * dmgMul ) );
		dmgMax = Math.max( dmgMin + 1, Math.round( MAX[i] * dmgMul ) );
		acc = ACC[i] + accPlus;
		eva = Math.max( 0, EVA[i] + evaPlus );
		drMax = DR[i] + drPlus / 2;
		defenseSkill = eva;
	}

	public boolean ranged(){
		return bolt >= 0;
	}

	//종: 클래스 이름을 대문자 밑줄로 (예: BlueSlime → SM_BLUE_SLIME) — 고유 기술 5개
	private static final java.util.HashMap<Class<?>, TamerPartner.Species> SPECIES = new java.util.HashMap<>();
	public TamerPartner.Species species(){
		TamerPartner.Species sp = SPECIES.get( getClass() );
		if (sp != null) return sp;
		String n = getClass().getSimpleName().replaceAll( "([a-z])([A-Z])", "$1_$2" ).toUpperCase( java.util.Locale.ROOT );
		try {
			sp = TamerPartner.Species.valueOf( "SM_" + n );
		} catch (Exception e){
			switch (kind){
				case RANGED:  sp = TamerPartner.Species.GENERIC_RANGED; break;
				case SPECIAL: sp = TamerPartner.Species.GENERIC_SPECIAL; break;
				default:      sp = TamerPartner.Species.GENERIC_MELEE; break;
			}
		}
		SPECIES.put( getClass(), sp );
		return sp;
	}

	@Override
	public int damageRoll(){
		return Random.NormalIntRange( dmgMin, dmgMax );
	}

	@Override
	public int attackSkill( Char target ){
		return acc;
	}

	@Override
	public int drRoll(){
		return super.drRoll() + Random.NormalIntRange( 0, drMax );
	}

	//소환서 궁극기 '이차원 강림' 동안 받는 피해 40% 감소
	@Override
	public void damage( int dmg, Object src ){
		if (dmg > 0 && buff( com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.Advent.class ) != null){
			dmg = Math.max( 1, Math.round( dmg * 0.6f ) );
		}
		super.damage( dmg, src );
	}

	@Override
	public float attackDelay(){
		float d = super.attackDelay();
		if (trait == Trait.QUICK) d *= 0.85f;
		if (trait == Trait.HEAVY) d *= 1.3f;
		return d;
	}

	@Override
	public float speed(){
		return super.speed() * spd;
	}

	// ───── 원거리 (원작 주술사와 같은 방식: 붙어 있으면 근접, 떨어져 있으면 탄)
	@Override
	protected boolean canAttack( Char enemy ){
		return super.canAttack( enemy )
				|| ranged() && (!mid() || Dungeon.level.distance( pos, enemy.pos ) <= MID_RANGE) && new Ballistica( pos, enemy.pos, Ballistica.MAGIC_BOLT ).collisionPos == enemy.pos;
	}

	@Override
	protected boolean doAttack( Char enemy ){
		if (!ranged() || Dungeon.level.adjacent( pos, enemy.pos )
				|| new Ballistica( pos, enemy.pos, Ballistica.MAGIC_BOLT ).collisionPos != enemy.pos){
			return super.doAttack( enemy );
		}
		if (sprite != null && (sprite.visible || enemy.sprite.visible)){
			sprite.zap( enemy.pos );
			return false;
		}
		zap();
		return true;
	}

	public static class SummonBolt {}

	private void zap(){
		spend( attackDelay() );
		Char enemy = this.enemy;
		if (enemy == null) return;
		if (hit( this, enemy, true )){
			int shots = (trait == Trait.DOUBLE && Random.Int( 5 ) == 0) ? 2 : 1;
			for (int s = 0; s < shots && enemy.isAlive(); s++){
				int dmg = damageRoll();
				if (mid()) dmg = Math.max( 1, Math.round( dmg * MID_FAR ) );
				dmg = procTrait( enemy, dmg );
				enemy.damage( dmg, new SummonBolt() );
			}
		} else if (enemy.sprite != null){
			enemy.sprite.showStatus( CharSprite.NEUTRAL, enemy.defenseVerb() );
		}
	}

	public void onZapComplete(){
		zap();
		next();
	}

	// ───── 특성
	@Override
	public int attackProc( Char enemy, int damage ){
		damage = super.attackProc( enemy, damage );
		if (mid() && Dungeon.level.adjacent( pos, enemy.pos )) damage = Math.round( damage * MID_NEAR );
		damage = procTrait( enemy, damage );
		if (trait == Trait.DOUBLE && (kind == TamerPartner.Kind.MELEE || mid()) && Random.Int( 4 ) == 0 && enemy.isAlive()){
			//연격: 25% 한 번 더 벰 (그 피해의 50%)
			enemy.damage( Math.max( 1, Math.round( damage * 0.5f ) ), this );
			if (enemy.sprite != null) enemy.sprite.flash();
		}
		return damage;
	}

	protected int procTrait( Char enemy, int damage ){
		SummonSignature sg = SummonSignature.of( this );
		if (sg != null) damage = sg.onBasic( this, enemy, damage );
		boolean boss = Char.hasProp( enemy, Property.BOSS ) || Char.hasProp( enemy, Property.MINIBOSS );
		switch (trait){
			case CHILL:   Buff.prolong( enemy, Chill.class, 2f ); break;
			case BURN:    if (Random.Int( 5 ) == 0 && !Dungeon.level.water[enemy.pos]) Buff.affect( enemy, Burning.class ).reignite( enemy ); break;
			case WEAKEN:  if (Random.Int( 10 ) < 3) Buff.prolong( enemy, Weakness.class, 3f ); break;
			case CRIPPLE: if (Random.Int( 10 ) < 3) Buff.prolong( enemy, Cripple.class, 2f ); break;
			case BLEED:   if (Random.Int( 4 ) == 0) Buff.affect( enemy, Bleeding.class ).set( Math.max( 1, damage * 0.4f ) ); break;
			case STUN:    if (!boss && Random.Int( 20 ) < 3) Buff.prolong( enemy, Paralysis.class, 1f ); break;
			case DAZE:    if (!boss && Random.Int( 10 ) < 3) Buff.prolong( enemy, Vertigo.class, 2f ); break;
			case BLIND:   if (Random.Int( 4 ) == 0) Buff.prolong( enemy, Blindness.class, 2f ); break;
			case SMASH:   if (Random.Int( 5 ) == 0){
							damage = Math.round( damage * 1.4f );
							if (enemy.sprite != null) enemy.sprite.showStatus( CharSprite.WARNING, Messages.get( SummonMob.class, "smash" ) );
						} break;
			case BERSERK: if (HP * 2 < HT) damage = Math.round( damage * 1.2f ); break;
			case SLAYER:  if (boss) damage = Math.round( damage * 1.25f ); break;
			case POISON:  if (Random.Int( 10 ) < 3) Buff.affect( enemy, Poison.class ).set( 3 + tier ); break;
			case ROOT:    if (!boss && Random.Int( 5 ) == 0 && !enemy.flying) Buff.prolong( enemy, Roots.class, 2f ); break;
			case TERROR:  if (!boss && Random.Int( 20 ) < 3) Buff.prolong( enemy, Terror.class, 3f ).object = id(); break;
			case PACK:
				for (int n : PathFinder.NEIGHBOURS8){
					Char c = Actor.findChar( enemy.pos + n );
					if (c != null && c != this && c.alignment == Alignment.ALLY){ damage = Math.round( damage * 1.15f ); break; }
				}
				break;
			default: break;
		}
		return damage;
	}

	@Override
	public int defenseProc( Char enemy, int damage ){
		damage = super.defenseProc( enemy, damage );
		if (trait == Trait.THORNS && enemy != null && enemy.isAlive() && Dungeon.level.adjacent( pos, enemy.pos )){
			enemy.damage( Random.IntRange( 1, 2 ) + tier / 2, this );
		}
		return damage;
	}

	//불러온 뒤 처음 움직일 때 최대 체력을 지금 공식으로 맞춤 (저장되지 않음)
	private boolean htChecked = false;

	@Override
	protected boolean act(){
		if (!htChecked){
			htChecked = true;
			TamerPartner.Bond hb = buff( TamerPartner.Bond.class );
			if (hb != null) hb.refreshHT();
		}
		if (alignment == Alignment.ALLY && Dungeon.hero != null && Dungeon.hero.isAlive()){
			LegendVoice.tick( this );
			tick++;
			if (trait == Trait.REGEN && tick % 3 == 0 && HP < HT) HP++;
			if (trait == Trait.HEAL_HERO && tick % (tier >= 4 ? 6 : 7) == 0) heal( Dungeon.hero, tier >= 4 ? 1 + tier : 1 + tier / 2 );
			if (trait == Trait.HEAL_ALL && tick % 5 == 0){
				heal( Dungeon.hero, 2 + tier );
				for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (m != this && m.alignment == Alignment.ALLY && Dungeon.level.distance( pos, m.pos ) <= 3) heal( m, 1 + tier );
				}
			}
		}
		return super.act();
	}

	//소환사와 자리를 바꿀 때 가끔 말을 걺 (5성)
	@Override
	public boolean interact( Char c ){
		boolean r = super.interact( c );
		if (c == Dungeon.hero) LegendVoice.maybe( this, LegendVoice.INTERACT, 0.2f );
		return r;
	}

	//적을 쓰러뜨렸을 때 가끔 한마디 (5성)
	@Override
	public void onAttackComplete(){
		Char e = enemy;
		super.onAttackComplete();
		if (e != null && !e.isAlive()) LegendVoice.maybe( this, LegendVoice.KILL, 0.3f );
	}

	private void heal( Char c, int amt ){
		if (c == null || !c.isAlive() || c.HP >= c.HT) return;
		if (Dungeon.level.distance( pos, c.pos ) > 6) return;
		int h = Math.min( amt, c.HT - c.HP );
		c.HP += h;
		if (c.sprite != null && c.sprite.visible){
			c.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( h ), FloatingText.HEALING );
			c.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 2 );
		}
	}

	@Override
	public String description(){
		StringBuilder evo = new StringBuilder();
		for (Class<? extends SummonMob> n : nextForms( getClass() )){
			if (evo.length() > 0) evo.append( ", " );
			evo.append( Messages.get( SummonMob.class, "evo_item", Messages.get( n, "name" ), tierOf( n ) ) );
		}
		return Messages.get( this, "desc" ) + "\n\n" + Messages.get( SummonMob.class, "trait_" + trait.name().toLowerCase( java.util.Locale.ENGLISH ) )
				+ (mid() ? "\n" + Messages.get( SummonMob.class, "mid", MID_RANGE, Math.round( MID_FAR * 100 ), Math.round( MID_NEAR * 100 ) ) : "")
				+ (SummonSignature.of( this ) != null ? "\n" + Messages.get( SummonMob.class, "basic", SummonSignature.of( this ).title(), SummonSignature.EVERY, SummonSignature.of( this ).desc() )
						+ "\n" + Messages.get( SummonMob.class, "active", TamerPartner.activeOf( this ).title() ) : "")
				+ "\n" + Messages.get( SummonMob.class, "tier", tier )
				+ (evo.length() > 0 ? "\n" + Messages.get( SummonMob.class, "evo", evo.toString() ) : "");
	}

	// ───── 등급별 종 (Summoning.pickSpecies)
	@SuppressWarnings("unchecked")
	public static final Class<? extends SummonMob>[][] TIERS = new Class[][]{
		{ Slime.class, BlueSlime.class, RedSlime.class, BlackSlime.class, Goblin.class, EarthWisp.class, Fairy.class, MudGolem.class,
				HornRabbit.class, Mushling.class, Firefly.class },
		{ StoneGolem.class, Kobold.class, GoblinShaman.class, GrayWolf.class, SpikeTurtle.class,
				Sapling.class, FrogKnight.class, Cockatrice.class,
				SlimeHeap.class, FrostSlime.class, FlameSlime.class, ShadowSlime.class, RockSpirit.class, FlowerFairy.class,
				ThunderRabbit.class, MushBrawler.class, LanternFly.class },
		{ Lizardman.class, RockGolem.class, Magitech.class, ElfArcher.class, OrcWarrior.class,
				Centaur.class, Salamander.class, DarkElf.class,
				HelmSlime.class, CrystalSlime.class, LavaSlime.class, VoidSlime.class, GoblinWarlock.class, EarthSpirit.class,
				FairyPrincess.class, WarRabbit.class, MushKnight.class, StarFly.class, KoboldCaptain.class, SilverWolf.class,
				IronTurtle.class, Treant.class, FrogCommander.class, VenomCockatrice.class },
		{ MonolithGolem.class, Minotaur.class, Harpy.class, Siren.class, Mermaid.class,
				Griffin.class, Unicorn.class, Dullahan.class,
				SlimeKing.class, GlacierSlime.class, VolcanoSlime.class, AbyssSlime.class, GoblinKing.class, EarthLord.class,
				FairyQueen.class, MoonRabbit.class, MushLord.class, AuroraFly.class, DragonKobold.class, Fenrir.class,
				MountainTurtle.class, ElderTreant.class, FrogKing.class, Basilisk.class },
		{ Astrea.class, Lunaris.class, Elysia.class, Garon.class, Silphina.class,
				Barkan.class, Kael.class, Freya.class },
	};

	// ───── 계통: 승급해 별이 오르면 그 별 이하의 상위 종으로 진화할 수 있음 (12-23 2판)
	//  1성 11종은 저마다 2·3·4성이, 태생 2성 6종은 저마다 3·4성이 하나씩 이어짐 (골렘·고블린은 원래 있던 종을 씀).
	//  계통에 들지 않는 태생 3·4성(리자드맨·미노타우로스 등)과 5성 전설은 소환으로만 얻음
	private static final java.util.HashMap<Class<? extends SummonMob>, Class<? extends SummonMob>[]> LINE = new java.util.HashMap<>();
	@SafeVarargs
	private static void line( Class<? extends SummonMob> from, Class<? extends SummonMob>... to ){ LINE.put( from, to ); }
	static {
		line( Slime.class, SlimeHeap.class ); line( SlimeHeap.class, HelmSlime.class ); line( HelmSlime.class, SlimeKing.class );
		line( BlueSlime.class, FrostSlime.class ); line( FrostSlime.class, CrystalSlime.class ); line( CrystalSlime.class, GlacierSlime.class );
		line( RedSlime.class, FlameSlime.class ); line( FlameSlime.class, LavaSlime.class ); line( LavaSlime.class, VolcanoSlime.class );
		line( BlackSlime.class, ShadowSlime.class ); line( ShadowSlime.class, VoidSlime.class ); line( VoidSlime.class, AbyssSlime.class );
		line( Goblin.class, GoblinShaman.class ); line( GoblinShaman.class, GoblinWarlock.class ); line( GoblinWarlock.class, GoblinKing.class );
		line( EarthWisp.class, RockSpirit.class ); line( RockSpirit.class, EarthSpirit.class ); line( EarthSpirit.class, EarthLord.class );
		line( Fairy.class, FlowerFairy.class ); line( FlowerFairy.class, FairyPrincess.class ); line( FairyPrincess.class, FairyQueen.class );
		line( MudGolem.class, StoneGolem.class ); line( StoneGolem.class, RockGolem.class ); line( RockGolem.class, MonolithGolem.class );
		line( HornRabbit.class, ThunderRabbit.class ); line( ThunderRabbit.class, WarRabbit.class ); line( WarRabbit.class, MoonRabbit.class );
		line( Mushling.class, MushBrawler.class ); line( MushBrawler.class, MushKnight.class ); line( MushKnight.class, MushLord.class );
		line( Firefly.class, LanternFly.class ); line( LanternFly.class, StarFly.class ); line( StarFly.class, AuroraFly.class );
		line( Kobold.class, KoboldCaptain.class ); line( KoboldCaptain.class, DragonKobold.class );
		line( GrayWolf.class, SilverWolf.class ); line( SilverWolf.class, Fenrir.class );
		line( SpikeTurtle.class, IronTurtle.class ); line( IronTurtle.class, MountainTurtle.class );
		line( Sapling.class, Treant.class ); line( Treant.class, ElderTreant.class );
		line( FrogKnight.class, FrogCommander.class ); line( FrogCommander.class, FrogKing.class );
		line( Cockatrice.class, VenomCockatrice.class ); line( VenomCockatrice.class, Basilisk.class );
	}

	//종의 별 (TIERS에서 찾음, 없으면 0)
	public static int tierOf( Class<?> c ){
		for (int t = 0; t < TIERS.length; t++) for (Class<?> k : TIERS[t]) if (k == c) return t + 1;
		return 0;
	}

	//바로 다음 모습들
	public static ArrayList<Class<? extends SummonMob>> nextForms( Class<?> c ){
		ArrayList<Class<? extends SummonMob>> out = new ArrayList<>();
		Class<? extends SummonMob>[] to = LINE.get( c );
		if (to != null) java.util.Collections.addAll( out, to );
		return out;
	}

	//별이 stars일 때 진화할 수 있는 모습: 갈래마다 갈 수 있는 가장 높은 종
	public static ArrayList<Class<? extends SummonMob>> evolutions( Class<?> c, int stars ){
		ArrayList<Class<? extends SummonMob>> out = new ArrayList<>();
		for (Class<? extends SummonMob> n : nextForms( c )){
			if (tierOf( n ) > stars) continue;
			ArrayList<Class<? extends SummonMob>> deeper = evolutions( n, stars );
			if (deeper.isEmpty()){
				if (!out.contains( n )) out.add( n );
			} else {
				for (Class<? extends SummonMob> d : deeper) if (!out.contains( d )) out.add( d );
			}
		}
		return out;
	}

	public static Class<? extends SummonMob> random( int stars ){
		return random( stars, null );
	}

	//skip에 이름(클래스 getName)이 든 종은 빼고 고름. 남는 종이 없으면 null
	public static Class<? extends SummonMob> random( int stars, java.util.Set<String> skip ){
		Class<? extends SummonMob>[] pool = TIERS[Math.max( 0, Math.min( 4, stars - 1 ) )];
		java.util.ArrayList<Class<? extends SummonMob>> left = new java.util.ArrayList<>();
		for (Class<? extends SummonMob> c : pool) if (skip == null || !skip.contains( c.getName() )) left.add( c );
		if (left.isEmpty()) return null;
		return left.get( Random.Int( left.size() ) );
	}

	public static class Slime extends SummonMob {
		{
			spriteClass = SummonSprite.Slime.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.1f, 1.0f, 1, 0, 0 );
			trait = Trait.SOFT;
		}
	}

	public static class BlueSlime extends SummonMob {
		{
			spriteClass = SummonSprite.BlueSlime.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.0f, 1.0f, 0, 0, 0 );
			trait = Trait.CHILL;
		}
	}

	public static class RedSlime extends SummonMob {
		{
			spriteClass = SummonSprite.RedSlime.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.0f, 1.0f, 0, 0, 0 );
			trait = Trait.BURN;
		}
	}

	public static class BlackSlime extends SummonMob {
		{
			spriteClass = SummonSprite.BlackSlime.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.0f, 1.0f, 0, 0, 0 );
			trait = Trait.WEAKEN;
		}
	}

	public static class Goblin extends SummonMob {
		{
			spriteClass = SummonSprite.Goblin.class;
			setup( 1, TamerPartner.Kind.MELEE, 0.9f, 1.0f, 0, 1, 2 );
			trait = Trait.QUICK;
		}
	}

	public static class EarthWisp extends SummonMob {
		{
			spriteClass = SummonSprite.EarthWisp.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.0f, 0.9f, 2, 0, 0 );
			trait = Trait.NONE;
			flying = true;
			properties.add( Property.INORGANIC );
		}
	}

	public static class Fairy extends SummonMob {
		{
			spriteClass = SummonSprite.Fairy.class;
			setup( 1, TamerPartner.Kind.SPECIAL, 0.8f, 0.8f, 0, 1, 3 );
			trait = Trait.HEAL_HERO;
			bolt = MagicMissile.RAINBOW;
			flying = true;
		}
	}

	public static class MudGolem extends SummonMob {
		{
			spd = 0.8f;
			spriteClass = SummonSprite.MudGolem.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.3f, 1.0f, 1, 0, -1 );
			trait = Trait.CRIPPLE;
			properties.add( Property.INORGANIC );
		}
	}

	public static class StoneGolem extends SummonMob {
		{
			spriteClass = SummonSprite.StoneGolem.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.35f, 1.0f, 3, 0, -1 );
			trait = Trait.NONE;
			properties.add( Property.INORGANIC );
		}
	}

	public static class Kobold extends SummonMob {
		{
			spriteClass = SummonSprite.Kobold.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.0f, 1.05f, 0, 1, 1 );
			trait = Trait.BLEED;
		}
	}

	public static class GoblinShaman extends SummonMob {
		{
			spriteClass = SummonSprite.GoblinShaman.class;
			setup( 2, TamerPartner.Kind.RANGED, 0.85f, 1.0f, 0, 1, 1 );
			trait = Trait.BURN;
			bolt = MagicMissile.FIRE;
		}
	}

	public static class GrayWolf extends SummonMob {
		{
			spd = 1.5f;
			spriteClass = SummonSprite.GrayWolf.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.0f, 1.0f, 0, 1, 2 );
			trait = Trait.PACK;
		}
	}

	public static class SpikeTurtle extends SummonMob {
		{
			spriteClass = SummonSprite.SpikeTurtle.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.2f, 0.9f, 2, 0, -1 );
			trait = Trait.THORNS;
		}
	}

	public static class Lizardman extends SummonMob {
		{
			spriteClass = SummonSprite.Lizardman.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.1f, 1.0f, 1, 1, 1 );
			trait = Trait.REGEN;
		}
	}

	public static class RockGolem extends SummonMob {
		{
			spriteClass = SummonSprite.RockGolem.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.35f, 1.05f, 3, 0, -2 );
			trait = Trait.STUN;
			properties.add( Property.INORGANIC );
		}
	}

	public static class Magitech extends SummonMob {
		{
			spriteClass = SummonSprite.Magitech.class;
			setup( 3, TamerPartner.Kind.RANGED, 0.95f, 1.05f, 1, 2, 0 );
			trait = Trait.NONE;
			bolt = MagicMissile.SHAMAN_BLUE;
			flying = true;
			properties.add( Property.INORGANIC );
		}
	}

	public static class ElfArcher extends SummonMob {
		{
			spriteClass = SummonSprite.ElfArcher.class;
			setup( 3, TamerPartner.Kind.RANGED, 0.85f, 1.05f, 0, 4, 2 );
			trait = Trait.NONE;
			bolt = MagicMissile.FORCE;
		}
	}

	public static class OrcWarrior extends SummonMob {
		{
			spriteClass = SummonSprite.OrcWarrior.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.15f, 1.05f, 1, 0, 0 );
			trait = Trait.BERSERK;
		}
	}

	public static class MonolithGolem extends SummonMob {
		{
			spd = 0.8f;
			spriteClass = SummonSprite.MonolithGolem.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.5f, 1.2f, 5, 0, -3 );
			trait = Trait.HEAVY;
			properties.add( Property.INORGANIC );
		}
	}

	public static class Minotaur extends SummonMob {
		{
			spriteClass = SummonSprite.Minotaur.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.2f, 1.1f, 2, 1, 0 );
			trait = Trait.SMASH;
		}
	}

	public static class Harpy extends SummonMob {
		{
			spd = 1.5f;
			spriteClass = SummonSprite.Harpy.class;
			setup( 4, TamerPartner.Kind.MELEE, 0.9f, 1.0f, 0, 2, 4 );
			trait = Trait.BLEED;
			flying = true;
		}
	}

	public static class Siren extends SummonMob {
		{
			spriteClass = SummonSprite.Siren.class;
			setup( 4, TamerPartner.Kind.RANGED, 0.9f, 1.0f, 0, 2, 2 );
			trait = Trait.DAZE;
			bolt = MagicMissile.SHAMAN_PURPLE;
			flying = true;
		}
	}

	public static class Mermaid extends SummonMob {
		{
			spriteClass = SummonSprite.Mermaid.class;
			setup( 4, TamerPartner.Kind.SPECIAL, 1.0f, 0.9f, 1, 1, 2 );
			trait = Trait.HEAL_HERO;
			bolt = MagicMissile.FROST;
			flying = true;
		}
	}

	public static class Astrea extends SummonMob {
		{
			spriteClass = SummonSprite.Astrea.class;
			setup( 5, TamerPartner.Kind.MELEE, 1.15f, 1.1f, 2, 3, 3 );
			trait = Trait.DOUBLE;
		}
	}

	public static class Lunaris extends SummonMob {
		{
			spriteClass = SummonSprite.Lunaris.class;
			setup( 5, TamerPartner.Kind.RANGED, 0.9f, 1.15f, 0, 3, 2 );
			trait = Trait.BLIND;
			bolt = MagicMissile.RAINBOW;
			flying = true;
		}
	}

	public static class Elysia extends SummonMob {
		{
			spriteClass = SummonSprite.Elysia.class;
			setup( 5, TamerPartner.Kind.SPECIAL, 1.0f, 0.9f, 1, 2, 2 );
			trait = Trait.HEAL_ALL;
			bolt = MagicMissile.BEACON;
			flying = true;
		}
	}

	public static class Garon extends SummonMob {
		{
			spriteClass = SummonSprite.Garon.class;
			setup( 5, TamerPartner.Kind.MELEE, 1.3f, 1.15f, 3, 1, 0 );
			trait = Trait.SLAYER;
		}
	}

	public static class Silphina extends SummonMob {
		{
			spriteClass = SummonSprite.Silphina.class;
			setup( 5, TamerPartner.Kind.RANGED, 0.9f, 1.05f, 0, 4, 3 );
			trait = Trait.DOUBLE;
			bolt = MagicMissile.FORCE;
		}
	}

	// ───── 12-21 추가 15종
	public static class HornRabbit extends SummonMob {
		{
			spriteClass = SummonSprite.HornRabbit.class;
			setup( 1, TamerPartner.Kind.MELEE, 0.85f, 1.0f, 0, 1, 3 );
			trait = Trait.QUICK;
			spd = 1.5f;
		}
	}

	public static class Mushling extends SummonMob {
		{
			spriteClass = SummonSprite.Mushling.class;
			setup( 1, TamerPartner.Kind.MELEE, 1.1f, 0.9f, 0, 0, 0 );
			trait = Trait.POISON;
		}
	}

	public static class Firefly extends SummonMob {
		{
			spriteClass = SummonSprite.Firefly.class;
			setup( 1, TamerPartner.Kind.RANGED, 0.75f, 0.9f, 0, 1, 3 );
			trait = Trait.BLIND;
			bolt = MagicMissile.BEACON;
			flying = true;
		}
	}

	public static class Sapling extends SummonMob {
		{
			spriteClass = SummonSprite.Sapling.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.2f, 0.9f, 1, 0, -1 );
			trait = Trait.ROOT;
			spd = 0.9f;
		}
	}

	public static class FrogKnight extends SummonMob {
		{
			spriteClass = SummonSprite.FrogKnight.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.05f, 1.0f, 1, 1, 1 );
			trait = Trait.DOUBLE;
		}
	}

	public static class Cockatrice extends SummonMob {
		{
			spriteClass = SummonSprite.Cockatrice.class;
			setup( 2, TamerPartner.Kind.MELEE, 0.95f, 1.0f, 0, 1, 1 );
			trait = Trait.STUN;
		}
	}

	public static class Centaur extends SummonMob {
		{
			spriteClass = SummonSprite.Centaur.class;
			setup( 3, TamerPartner.Kind.RANGED, 1.0f, 1.0f, 1, 3, 1 );
			trait = Trait.CRIPPLE;
			bolt = MagicMissile.FORCE;
			spd = 1.5f;
		}
	}

	public static class Salamander extends SummonMob {
		{
			spriteClass = SummonSprite.Salamander.class;
			setup( 3, TamerPartner.Kind.MID, 1.0f, 1.0f, 0, 1, 1 );
			trait = Trait.BURN;
			bolt = MagicMissile.FIRE;
			properties.add( Property.FIERY );
		}
	}

	public static class DarkElf extends SummonMob {
		{
			spriteClass = SummonSprite.DarkElf.class;
			setup( 3, TamerPartner.Kind.MELEE, 0.95f, 1.05f, 0, 3, 4 );
			trait = Trait.BLEED;
		}
	}

	public static class Griffin extends SummonMob {
		{
			spriteClass = SummonSprite.Griffin.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.15f, 1.05f, 1, 2, 2 );
			trait = Trait.STUN;
			flying = true;
			spd = 1.5f;
		}
	}

	public static class Unicorn extends SummonMob {
		{
			spriteClass = SummonSprite.Unicorn.class;
			setup( 4, TamerPartner.Kind.SPECIAL, 1.1f, 1.0f, 1, 2, 2 );
			trait = Trait.HEAL_HERO;
			spd = 1.25f;
		}
	}

	public static class Dullahan extends SummonMob {
		{
			spriteClass = SummonSprite.Dullahan.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.25f, 1.1f, 3, 1, -1 );
			trait = Trait.TERROR;
			properties.add( Property.UNDEAD );
		}
	}

	public static class Barkan extends SummonMob {
		{
			spriteClass = SummonSprite.Barkan.class;
			setup( 5, TamerPartner.Kind.MELEE, 1.5f, 0.95f, 6, 1, -1 );
			trait = Trait.THORNS;
		}
	}

	public static class Kael extends SummonMob {
		{
			spriteClass = SummonSprite.Kael.class;
			setup( 5, TamerPartner.Kind.MID, 0.95f, 1.15f, 0, 4, 5 );
			trait = Trait.BLEED;
			spd = 1.25f;
			bolt = MagicMissile.SHADOW;
		}
	}

	public static class Freya extends SummonMob {
		{
			spriteClass = SummonSprite.Freya.class;
			setup( 5, TamerPartner.Kind.RANGED, 0.95f, 1.1f, 1, 3, 2 );
			trait = Trait.CHILL;
			bolt = MagicMissile.FROST;
			flying = true;
		}
	}

	// ───── 12-23 진화형 41종 (tools/art-src/summoner/evo.py·slimes2.py·epic/evo4.py)
	public static class SlimeHeap extends SummonMob {
		{
			spriteClass = SummonSprite.SlimeHeap.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.2f, 1.0f, 1, 0, 0 );
			trait = Trait.SOFT;
		}
	}

	public static class HelmSlime extends SummonMob {
		{
			spriteClass = SummonSprite.HelmSlime.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.25f, 1.0f, 3, 1, 0 );
			trait = Trait.SOFT;
		}
	}

	public static class SlimeKing extends SummonMob {
		{
			spriteClass = SummonSprite.SlimeKing.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.4f, 1.05f, 3, 1, 0 );
			trait = Trait.SOFT;
		}
	}

	public static class FrostSlime extends SummonMob {
		{
			spriteClass = SummonSprite.FrostSlime.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.1f, 1.0f, 1, 0, 0 );
			trait = Trait.CHILL;
		}
	}

	public static class CrystalSlime extends SummonMob {
		{
			spriteClass = SummonSprite.CrystalSlime.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.15f, 1.05f, 2, 1, 0 );
			trait = Trait.CHILL;
		}
	}

	public static class GlacierSlime extends SummonMob {
		{
			spriteClass = SummonSprite.GlacierSlime.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.3f, 1.1f, 3, 1, -1 );
			trait = Trait.CHILL;
		}
	}

	public static class FlameSlime extends SummonMob {
		{
			spriteClass = SummonSprite.FlameSlime.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.05f, 1.05f, 0, 1, 0 );
			trait = Trait.BURN;
		}
	}

	public static class LavaSlime extends SummonMob {
		{
			spriteClass = SummonSprite.LavaSlime.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.2f, 1.05f, 2, 0, 0 );
			trait = Trait.BURN;
		}
	}

	public static class VolcanoSlime extends SummonMob {
		{
			spriteClass = SummonSprite.VolcanoSlime.class;
			setup( 4, TamerPartner.Kind.MID, 1.3f, 1.15f, 3, 1, -1 );
			trait = Trait.BURN;
			bolt = MagicMissile.FIRE;
		}
	}

	public static class ShadowSlime extends SummonMob {
		{
			spriteClass = SummonSprite.ShadowSlime.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.0f, 1.05f, 0, 1, 2 );
			trait = Trait.WEAKEN;
		}
	}

	public static class VoidSlime extends SummonMob {
		{
			spriteClass = SummonSprite.VoidSlime.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.05f, 1.1f, 1, 2, 1 );
			trait = Trait.WEAKEN;
		}
	}

	public static class AbyssSlime extends SummonMob {
		{
			spriteClass = SummonSprite.AbyssSlime.class;
			setup( 4, TamerPartner.Kind.MID, 1.2f, 1.15f, 2, 2, 0 );
			trait = Trait.WEAKEN;
			bolt = MagicMissile.SHADOW;
		}
	}

	public static class GoblinWarlock extends SummonMob {
		{
			spriteClass = SummonSprite.GoblinWarlock.class;
			setup( 3, TamerPartner.Kind.RANGED, 0.95f, 1.05f, 1, 2, 1 );
			trait = Trait.BURN;
			bolt = MagicMissile.FIRE;
		}
	}

	public static class GoblinKing extends SummonMob {
		{
			spriteClass = SummonSprite.GoblinKing.class;
			setup( 4, TamerPartner.Kind.MID, 1.15f, 1.1f, 2, 2, 0 );
			trait = Trait.BURN;
			bolt = MagicMissile.FIRE;
		}
	}

	public static class RockSpirit extends SummonMob {
		{
			spriteClass = SummonSprite.RockSpirit.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.15f, 0.95f, 3, 0, 0 );
			trait = Trait.STUN;
			flying = true;
			properties.add( Property.INORGANIC );
		}
	}

	public static class EarthSpirit extends SummonMob {
		{
			spriteClass = SummonSprite.EarthSpirit.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.2f, 1.0f, 4, 1, 0 );
			trait = Trait.STUN;
			flying = true;
			properties.add( Property.INORGANIC );
		}
	}

	public static class EarthLord extends SummonMob {
		{
			spriteClass = SummonSprite.EarthLord.class;
			setup( 4, TamerPartner.Kind.MID, 1.35f, 1.1f, 5, 1, -1 );
			trait = Trait.STUN;
			flying = true;
			properties.add( Property.INORGANIC );
			bolt = MagicMissile.EARTH;
		}
	}

	public static class FlowerFairy extends SummonMob {
		{
			spriteClass = SummonSprite.FlowerFairy.class;
			setup( 2, TamerPartner.Kind.SPECIAL, 0.85f, 0.85f, 0, 1, 3 );
			trait = Trait.HEAL_HERO;
			bolt = MagicMissile.RAINBOW;
			flying = true;
		}
	}

	public static class FairyPrincess extends SummonMob {
		{
			spriteClass = SummonSprite.FairyPrincess.class;
			setup( 3, TamerPartner.Kind.SPECIAL, 0.9f, 0.9f, 0, 2, 3 );
			trait = Trait.HEAL_HERO;
			bolt = MagicMissile.RAINBOW;
			flying = true;
		}
	}

	public static class FairyQueen extends SummonMob {
		{
			spriteClass = SummonSprite.FairyQueen.class;
			setup( 4, TamerPartner.Kind.SPECIAL, 1.0f, 1.0f, 1, 2, 3 );
			trait = Trait.HEAL_HERO;
			bolt = MagicMissile.RAINBOW;
			flying = true;
		}
	}

	public static class ThunderRabbit extends SummonMob {
		{
			spriteClass = SummonSprite.ThunderRabbit.class;
			setup( 2, TamerPartner.Kind.MELEE, 0.9f, 1.0f, 0, 1, 3 );
			trait = Trait.QUICK;
			spd = 1.5f;
		}
	}

	public static class WarRabbit extends SummonMob {
		{
			spriteClass = SummonSprite.WarRabbit.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.0f, 1.1f, 1, 2, 2 );
			trait = Trait.QUICK;
			spd = 1.5f;
		}
	}

	public static class MoonRabbit extends SummonMob {
		{
			spriteClass = SummonSprite.MoonRabbit.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.05f, 1.1f, 1, 3, 4 );
			trait = Trait.QUICK;
			spd = 1.5f;
		}
	}

	public static class MushBrawler extends SummonMob {
		{
			spriteClass = SummonSprite.MushBrawler.class;
			setup( 2, TamerPartner.Kind.MELEE, 1.15f, 1.0f, 1, 0, 0 );
			trait = Trait.POISON;
		}
	}

	public static class MushKnight extends SummonMob {
		{
			spriteClass = SummonSprite.MushKnight.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.2f, 1.0f, 3, 1, 0 );
			trait = Trait.POISON;
		}
	}

	public static class MushLord extends SummonMob {
		{
			spriteClass = SummonSprite.MushLord.class;
			setup( 4, TamerPartner.Kind.MID, 1.3f, 1.05f, 2, 2, 0 );
			trait = Trait.POISON;
			bolt = MagicMissile.POISON;
		}
	}

	public static class LanternFly extends SummonMob {
		{
			spriteClass = SummonSprite.LanternFly.class;
			setup( 2, TamerPartner.Kind.RANGED, 0.8f, 0.95f, 0, 2, 3 );
			trait = Trait.BLIND;
			bolt = MagicMissile.BEACON;
			flying = true;
		}
	}

	public static class StarFly extends SummonMob {
		{
			spriteClass = SummonSprite.StarFly.class;
			setup( 3, TamerPartner.Kind.RANGED, 0.85f, 1.05f, 0, 3, 3 );
			trait = Trait.BLIND;
			bolt = MagicMissile.BEACON;
			flying = true;
		}
	}

	public static class AuroraFly extends SummonMob {
		{
			spriteClass = SummonSprite.AuroraFly.class;
			setup( 4, TamerPartner.Kind.RANGED, 0.95f, 1.1f, 0, 3, 3 );
			trait = Trait.BLIND;
			bolt = MagicMissile.BEACON;
			flying = true;
		}
	}

	public static class KoboldCaptain extends SummonMob {
		{
			spriteClass = SummonSprite.KoboldCaptain.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.1f, 1.05f, 2, 2, 1 );
			trait = Trait.BLEED;
		}
	}

	public static class DragonKobold extends SummonMob {
		{
			spriteClass = SummonSprite.DragonKobold.class;
			setup( 4, TamerPartner.Kind.MID, 1.2f, 1.15f, 2, 2, 1 );
			trait = Trait.BLEED;
			bolt = MagicMissile.FIRE;
		}
	}

	public static class SilverWolf extends SummonMob {
		{
			spriteClass = SummonSprite.SilverWolf.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.05f, 1.05f, 1, 2, 2 );
			trait = Trait.PACK;
			spd = 1.5f;
		}
	}

	public static class Fenrir extends SummonMob {
		{
			spriteClass = SummonSprite.Fenrir.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.15f, 1.15f, 1, 3, 2 );
			trait = Trait.PACK;
			spd = 1.5f;
		}
	}

	public static class IronTurtle extends SummonMob {
		{
			spriteClass = SummonSprite.IronTurtle.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.3f, 0.95f, 4, 0, -1 );
			trait = Trait.THORNS;
		}
	}

	public static class MountainTurtle extends SummonMob {
		{
			spriteClass = SummonSprite.MountainTurtle.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.45f, 1.0f, 6, 0, -2 );
			trait = Trait.THORNS;
			spd = 0.9f;
		}
	}

	public static class Treant extends SummonMob {
		{
			spriteClass = SummonSprite.Treant.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.3f, 1.0f, 2, 0, -1 );
			trait = Trait.ROOT;
			spd = 0.9f;
		}
	}

	public static class ElderTreant extends SummonMob {
		{
			spriteClass = SummonSprite.ElderTreant.class;
			setup( 4, TamerPartner.Kind.MELEE, 1.4f, 1.1f, 4, 1, -2 );
			trait = Trait.ROOT;
			spd = 0.9f;
		}
	}

	public static class FrogCommander extends SummonMob {
		{
			spriteClass = SummonSprite.FrogCommander.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.15f, 1.05f, 2, 2, 1 );
			trait = Trait.DOUBLE;
		}
	}

	public static class FrogKing extends SummonMob {
		{
			spriteClass = SummonSprite.FrogKing.class;
			setup( 4, TamerPartner.Kind.MID, 1.25f, 1.1f, 2, 2, 1 );
			trait = Trait.DOUBLE;
			bolt = MagicMissile.FORCE;
		}
	}

	public static class VenomCockatrice extends SummonMob {
		{
			spriteClass = SummonSprite.VenomCockatrice.class;
			setup( 3, TamerPartner.Kind.MELEE, 1.05f, 1.05f, 1, 2, 1 );
			trait = Trait.POISON;
		}
	}

	public static class Basilisk extends SummonMob {
		{
			spriteClass = SummonSprite.Basilisk.class;
			setup( 4, TamerPartner.Kind.MID, 1.15f, 1.15f, 2, 2, 1 );
			trait = Trait.STUN;
			spd = 1.25f;
			bolt = MagicMissile.POISON;
		}
	}
}
