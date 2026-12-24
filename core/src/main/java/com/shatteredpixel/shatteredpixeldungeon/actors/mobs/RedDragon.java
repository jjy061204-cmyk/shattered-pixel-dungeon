/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 25층 고룡의 둥지 보스: 붉은 고룡
 *  - 벽화 이야기의 고룡. 요그를 봉인하던 용이 오랜 잠 끝에 타락의 기운에 물든 모습
 *  - 몸이 5x5칸: 가운데 칸이 본체, 둘레 24칸은 부위 칸(Part). 부위 칸에 입힌 피해는 본체로 감
 *  - 오른쪽·왼쪽 중 한쪽을 바라봄. 영웅이 붙은 자리에 따라 공격이 다름
 *      앞 = 머리(물기·짧은 불길), 옆 앞쪽 = 앞발(할퀴기), 옆 뒤쪽 = 날개(날개 치기, 밀쳐 냄), 뒤 = 꼬리(꼬리 휘두르기, 넘어짐)
 *      멀리 = 다가오거나(2턴에 한 칸) 불덩이
 *  - 모든 공격은 주홍빛 예고 칸을 먼저 보여 주고 다음 차례에 들어옴 (시간제한 없음, 피할 수 없는 원거리 공격 없음)
 *  - 근접 공격을 두세 번 몰아친 뒤에는 1~2턴 숨을 고름 (그동안은 공격하지 않음: 때릴 틈)
 *  - 몰아치던 중에 적이 몸을 빼면 곧장 쫓아오지 않고, 한 번은 앞발을 뻗어 한두 칸 떨어진 자리까지 할퀴려 듦 (1턴 예고)
 *  - 두꺼운 비늘: 물리 피해(무기·몸으로 치는 공격) 20% 감소, 모든 속성 피해(모드 속성 피해와 원작 불·냉기·번개) 30% 감소
 *  - 근접 공격·내려찍기·짓밟기에 맞으면 연소와 따로 작은 화염 피해가 묻어남
 *  - 체력 75%·50%·25%마다 방 끝으로 날아가 2턴 동안 숨을 들이마신 뒤, 제자리에서 고개만 돌려 부채꼴을
 *      다섯(도전 모드 여섯) 갈래로 나눠 한 턴에 한 갈래씩 쓸어 내는 브레스. 다음에 탈 갈래가 늘 한 턴 앞서 밝게 표시됨
 *      영웅이 있는 쪽 끝부터 쓸기 시작함 → 다음 갈래로 비켜섰다가 이미 탄 자리로 돌아가거나, 기둥 뒤·금빛 샘·고룡 옆구리로 피함
 *      영웅이 어떻게 움직여도 피할 수 없으면 영웅 곁 두 칸 안에 그늘을 하나 남김
 *  - 단계: 1(100~75) 기본 / 2(75~50) 용암이 넘치고 불덩이 둘 / 3(50~25) 요그의 타락: 맞으면 회복이 멈춤 / 4(25~0) 분노
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.DragonFlame;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.watabou.utils.Reflection;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Dread;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicalSleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonBreathJet;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonFireball;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonFlameBurst;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonFx;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonSwipe;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.DragonFlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionChapter;
import com.shatteredpixel.shatteredpixeldungeon.levels.DragonBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.RedDragonSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;

public class RedDragon extends Mob {

	//고룡 전용 예고 색: 주홍
	public static final int WARN = 0xFF5A1E;

	{
		spriteClass = RedDragonSprite.class;

		HP = HT = 1000;
		defenseSkill = 30;
		EXP = 60;
		lootChance = 0;
		viewDistance = 16;

		flying = true;		//덫·풀을 밟지 않음 (용암에는 들어가지 않음)
		state = PASSIVE;

		properties.add( Property.BOSS );
		properties.add( Property.LARGE );
		properties.add( Property.FIERY );
		properties.add( Property.IMMOVABLE );
	}

	public static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	public RedDragon(){
		super();
		if (stronger()) HP = HT = 1250;
	}

	// ───── 몸 ─────

	//바라보는 쪽: +1 오른쪽, -1 왼쪽
	public int facing = 1;
	private boolean awake = false;

	public boolean awake(){
		return awake;
	}

	//연타 뒤 숨을 고르는 중 (그림이 헐떡임)
	public boolean resting(){
		return resting;
	}

	private static int W(){
		return Dungeon.level.width();
	}

	private int cx(){ return pos % W(); }
	private int cy(){ return pos / W(); }

	//본체 기준 (dx, dy) 칸, 지도 밖이면 -1
	private int at( int dx, int dy ){
		return at( pos, dx, dy );
	}

	private static int at( int center, int dx, int dy ){
		int w = W();
		int x = center % w + dx, y = center / w + dy;
		if (x < 0 || y < 0 || x >= w || y >= Dungeon.level.height()) return -1;
		return x + y * w;
	}

	//5x5 몸이 차지하는 칸
	public boolean inBody( int cell ){
		return inBody( pos, cell );
	}

	private static boolean inBody( int center, int cell ){
		if (cell < 0) return false;
		int w = W();
		return Math.abs( cell % w - center % w ) <= 2 && Math.abs( cell / w - center / w ) <= 2;
	}

	//이 칸을 가운데로 5x5 몸이 설 수 있는지 (지형만)
	private boolean fits( int center ){
		if (!(Dungeon.level instanceof DragonBossLevel)) return false;
		DragonBossLevel lv = (DragonBossLevel) Dungeon.level;
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			int c = at( center, dx, dy );
			if (c == -1 || !lv.inArena( c )) return false;
			if (lv.solid[c] || lv.pit[c] || (lv.lava != null && lv.lava[c])) return false;
		}
		return true;
	}

	private ArrayList<Part> parts(){
		ArrayList<Part> out = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof Part && m.isAlive()) out.add( (Part) m );
		}
		return out;
	}

	public static RedDragon find(){
		if (Dungeon.level == null) return null;
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof RedDragon && m.isAlive()) return (RedDragon) m;
		}
		return null;
	}

	//레벨을 만들 때 둘레 24칸 부위를 함께 놓음 (이때는 Dungeon.level 이 아직 이 층이 아니라서 폭을 받음)
	public static ArrayList<Part> makeParts( int center, int width ){
		ArrayList<Part> out = new ArrayList<>();
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			if (dx == 0 && dy == 0) continue;
			Part p = new Part();
			p.ox = dx; p.oy = dy;
			p.pos = center + dx + dy * width;
			out.add( p );
		}
		return out;
	}

	//혹시 빠진 부위가 있으면 다시 붙임 (예전 저장 등)
	private void ensureParts(){
		HashSet<Integer> have = new HashSet<>();
		for (Part p : parts()) have.add( (p.ox + 2) + (p.oy + 2) * 5 );
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			if (dx == 0 && dy == 0) continue;
			if (have.contains( (dx + 2) + (dy + 2) * 5 )) continue;
			int c = at( dx, dy );
			if (c == -1) continue;
			Char ch = Actor.findChar( c );
			if (ch != null && !(ch instanceof Part) && ch != this) shove( ch, pos, false );
			if (Actor.findChar( c ) != null) continue;
			Part p = new Part();
			p.ox = dx; p.oy = dy; p.pos = c;
			p.HT = HT; p.HP = HP;
			p.alignment = alignment;
			GameScene.add( p );
		}
	}

	private void placeParts(){
		for (Part p : parts()){
			p.pos = at( p.ox, p.oy );
			p.HT = HT; p.HP = HP;
			if (p.sprite != null) p.sprite.place( p.pos );
		}
	}

	//몸을 옮김 (걷기·날아가 앉기): 본체와 부위를 한꺼번에
	private void relocate( int center, boolean walk ){
		int from = pos;
		pos = center;
		placeParts();
		if (sprite instanceof RedDragonSprite){
			if (walk) ((RedDragonSprite) sprite).stomp( from, center );
			else sprite.place( center );
		}
	}

	// ───── 단계·체력 ─────

	private int breathsDone = 0;   //지난 체력 구간 수 (0~3)
	private boolean wantBreath = false;
	public int phase = 1;

	private int nextThreshold(){
		if (breathsDone >= 3) return -1;
		return Math.round( HT * (3 - breathsDone) / 4f );
	}

	public boolean corrupted(){
		return phase >= 3;
	}

	//날아가 있는 동안만 맞지 않음 (날개가 찢겨 땅에서 숨을 들이마실 때는 맞음)
	private boolean airborne(){
		return (bStage > 0 && !grounded) || diving;
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		//가운데 본체 칸은 둘레 부위에 둘러싸여 닿을 수 없으므로, 동료(몹)는 본체 대신 부위 칸을 노리게 함
		//(원작 동료 AI는 한 번 고른 적을 닿지 못해도 계속 노림 — 거울상이 가만히 서 있던 까닭)
		if (!viaPart && effect != null && Mob.class.isAssignableFrom( effect )) return true;
		return bodyInvulnerable( effect );
	}

	public boolean bodyInvulnerable( Class effect ){
		return airborne() || super.isInvulnerable( effect );
	}

	private boolean viaPart = false;

	//모든 속성 피해 30% 덜 받음 (정령 속성·에테르 — ElementalDamage.hit 이 Char.damage 를 거치며 여기서 줄어듦)
	@Override
	public float resist( Class effect ) {
		float r = super.resist( effect );
		if (effect != null && ElementalDamage.class.isAssignableFrom( effect )) r *= 0.7f;
		//해로운 상태(지속 시간·지속 피해)는 70% 줄어든 30%만 (부식은 그대로)
		if (effect != null && negativeBuff( effect )) r *= DEBUFF_MULT;
		return r;
	}

	public static final float DEBUFF_MULT = 0.3f;
	private static final java.util.HashMap<Class, Boolean> NEG = new java.util.HashMap<>();

	//해로운 상태 버프인지 (부식은 빼고). 버프 종류마다 한 번만 만들어 봄
	public static boolean negativeBuff( Class effect ){
		if (!Buff.class.isAssignableFrom( effect ) || effect == Corrosion.class) return false;
		Boolean b = NEG.get( effect );
		if (b == null){
			try {
				Buff inst = (Buff) Reflection.newInstance( effect );
				b = inst != null && inst.type == Buff.buffType.NEGATIVE;
			} catch (Exception e){
				b = false;
			}
			NEG.put( effect, b );
		}
		return b;
	}

	//움직이지 않는 몸이라 원작에선 어지러움에 면역이지만, 고룡은 비틀거림으로 받음
	@Override
	public boolean isImmune( Class effect ) {
		if (effect == Vertigo.class) return false;
		return super.isImmune( effect );
	}

	//잠(마법 수면·수면)은 느려짐 3턴으로 바꿔 받음 (잠든 채 깨지 않는 일이 없게, 마비는 면역)
	@Override
	public synchronized boolean add( Buff buff ) {
		if (buff instanceof MagicalSleep || buff instanceof Sleep){
			if (awake && isAlive()) Buff.prolong( this, Slow.class, 10f );
			return false;
		}
		return super.add( buff );
	}

	//매혹·공포의 대상은 노리지 않음
	private boolean shuns( Char c ){
		Charm ch = buff( Charm.class );
		if (ch != null && ch.object == c.id()) return true;
		Terror t = buff( Terror.class );
		if (t != null && t.object == c.id()) return true;
		return false;
	}

	//원작의 원소 피해 출처 (불·냉기·번개)
	private static final Class<?>[] VANILLA_ELEMENTAL = {
			com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity.class,
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast.class,
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFrost.class,
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightning.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blazing.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Shocking.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Chilling.class,
			Burning.class, Frost.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill.class,
			com.shatteredpixel.shatteredpixeldungeon.levels.traps.ShockingTrap.class,
			com.shatteredpixel.shatteredpixeldungeon.levels.traps.StormTrap.class
	};

	private static boolean vanillaElemental( Class<?> c ){
		for (Class<?> v : VANILLA_ELEMENTAL) if (v.isAssignableFrom( c )) return true;
		return false;
	}

	//몸이 25칸이라 한 번의 범위 공격(번개 사슬·가스·휩쓸기 등)이 여러 칸에 맞아도 한 번만 셈
	private Object lastHitKey = null;
	private float lastHitTime = -1;

	@Override
	public void damage( int dmg, Object src ) {
		Object key = src == null ? null : (src instanceof Char ? src : src.getClass());
		if (key != null && key == lastHitKey && Actor.now() == lastHitTime) return;
		lastHitKey = key;
		lastHitTime = Actor.now();

		if (!awake) awaken();
		//두꺼운 비늘: 물리 피해 20% 감소, 원작의 불·냉기·번개 피해 30% 감소 (모드 속성 피해 30%는 resist 에서)
		if (dmg > 0 && src != null){
			float f = 1f;
			if (src instanceof ElementalDamage) f = 1f;
			else if (vanillaElemental( src.getClass() )) f = 0.7f;
			else if (src instanceof Char || src instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon) f = 0.8f;
			if (f < 1f) dmg = Math.max( 1, Math.round( dmg * f ) );
		}
		if (airborne() || (wantBreath && bStage == 0)){
			if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "invulnerable" ) );
			return;
		}
		int t = nextThreshold();
		if (t > 0 && HP - dmg < t) dmg = Math.max( 0, HP - t );

		int pre = HP;
		super.damage( dmg, src );

		LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
		if (lock != null && src != null && !isImmune( src.getClass() )){
			lock.addTime( (pre - HP) * 0.5f );
		}
		if (pre > HP && isAlive() && sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).flinch();

		if (t > 0 && isAlive() && HP <= t){
			HP = t;
			wantBreath = true;
		}
		if (HP <= HT / 2 && !BossHealthBar.isBleeding() && isAlive()){
			BossHealthBar.bleed( true );
			if (Dungeon.level instanceof DragonBossLevel) ((DragonBossLevel) Dungeon.level).playLevelMusicLater();
		}
		for (Part p : parts()){ p.HP = HP; p.HT = HT; }
	}

	// ───── 부위 파괴 ─────
	//머리·앞발·날개·꼬리에 따로 쌓이는 손상. 다 차면 그 부위가 부서지고 고룡이 2턴 비틀거림, 그 부위 공격이 약해짐
	public static final int BP_HEAD = 0, BP_CLAW = 1, BP_WING = 2, BP_TAIL = 3;
	private int[] partDmg = new int[4];
	private boolean[] broken = new boolean[4];

	public boolean broken( int part ){
		return broken[part];
	}

	private int breakAt(){
		return Math.round( HT * 0.10f );
	}

	//부위 칸(본체 기준 ox, oy)이 지금 바라보는 쪽에서 어느 부위인지 (-1: 몸통 안쪽)
	private int partZone( int ox, int oy ){
		int fx = ox * facing;
		if (fx >= 2) return BP_HEAD;
		if (fx <= -2) return BP_TAIL;
		if (Math.abs( oy ) >= 2) return fx >= 0 ? BP_CLAW : BP_WING;
		return -1;
	}

	void damageFromPart( Part p, int dmg, Object src ){
		int pre = HP;
		viaPart = true;
		try {
			damage( dmg, src );
		} finally {
			viaPart = false;
		}
		int lost = pre - HP;
		if (lost <= 0 || !isAlive()) return;
		int z = partZone( p.ox, p.oy );
		if (z < 0 || broken[z]) return;
		partDmg[z] += lost;
		if (partDmg[z] >= breakAt()) breakPart( z );
	}

	private void breakPart( int z ){
		broken[z] = true;
		//예고해 둔 공격은 취소하고 2턴 비틀거림 (브레스 중에는 브레스를 이어 감)
		if (bStage == 0){
			cancelPending();
			recover = Math.max( recover, 2 );
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).stagger();
		}
		for (Part p : parts()){
			if (partZone( p.ox, p.oy ) == z) DragonFx.show( DragonFx.SHATTER, p.pos, facing < 0, false, Random.Float( 0.15f ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.2f );
		PixelScene.shake( 2, 0.4f );
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "broken_" + z ) );
		GLog.p( Messages.get( this, "break_" + z ) );
	}

	@Override
	public String description() {
		String d = super.description();
		StringBuilder b = new StringBuilder();
		for (int i = 0; i < 4; i++){
			if (!broken[i]) continue;
			if (b.length() > 0) b.append( ", " );
			b.append( Messages.get( this, "part_" + i ) );
		}
		if (b.length() > 0) d += "\n\n" + Messages.get( this, "broken_list", b.toString() );
		return d;
	}

	@Override
	public int defenseSkill( Char enemy ) {
		return airborne() ? INFINITE_EVASION : super.defenseSkill( enemy );
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 4, 14 );
	}

	@Override
	public boolean surprisedBy( Char enemy, boolean attacking ) {
		return !awake && super.surprisedBy( enemy, attacking );
	}

	// ───── 깨어남 ─────

	public void awaken(){
		if (awake) return;
		//고룡의 둥지 보스 방: 횃불이 켜지고 포효하는 입장 컷씬 (깨어나는 일은 컷씬이 맡음)
		if (Dungeon.level instanceof DragonBossLevel && ((DragonBossLevel) Dungeon.level).startIntro( this )) return;
		wakeSilently();
		BossHealthBar.assignBoss( this );
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).roar();
		PixelScene.shake( 3, 1f );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 0.7f );
		yell( Messages.get( this, "notice" ) );
	}

	//싸움 상태로만 바꿈 (그림은 컷씬이 깨움)
	public void wakeSilently(){
		if (awake) return;
		awake = true;
		state = HUNTING;
		enemySeen = true;
		Char h = Dungeon.hero;
		if (h != null) facing = h.pos % W() >= cx() ? 1 : -1;
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).face( facing );
		if (Dungeon.level instanceof DragonBossLevel) ((DragonBossLevel) Dungeon.level).onFightStart();
		fireCD = 3;
		recover = 1;	//깨어나며 포효하는 데 한 턴
	}

	//입장 컷씬의 포효: 날개를 펴고 울부짖음 (땅이 크게 울림)
	public void introRoar(){
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).roarIntro();
		PixelScene.shake( 4, 1.6f );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 0.55f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.5f, 0.5f );
		yell( Messages.get( this, "notice" ) );
	}

	@Override
	public void notice() {
		super.notice();
		//입장 컷씬 중에는 컷씬 끝에 체력바가 나타남
		if (awake && !BossHealthBar.isAssigned() && !com.shatteredpixel.shatteredpixeldungeon.levels.DragonIntro.running()) BossHealthBar.assignBoss( this );
	}

	@Override
	protected boolean getCloser( int target ) {
		return false;
	}

	@Override
	protected boolean getFurther( int target ) {
		return false;
	}

	@Override
	protected boolean canAttack( Char enemy ) {
		return false;
	}

	// ───── 행동 ─────

	//예고해 둔 공격
	//P_TONGUE(2)는 예전 저장의 '짧은 불길' 자리를 그대로 씀
	private static final int P_NONE = 0, P_BITE = 1, P_TONGUE = 2, P_CLAW = 3, P_WING = 4, P_TAIL = 5,
			P_MOVE = 6, P_TURN = 7, P_FIRE = 8, P_FLOOD = 9, P_SLAM = 10, P_REACH = 11, P_DIVE = 12, P_FLAME_CLAW = 13;
	private int clawCount = 0;	//앞발 할퀴기 횟수 (세 번째는 2턴 모았다가 불꽃 발톱)
	private int diveCD = 3;
	private boolean diving = false;	//강습: 날아올라 떠 있음 (맞지 않음)
	private int pendWait = 0;       //2턴 예고: 남은 기다림
	private int slamCD = 4;
	private boolean grounded = false;	//날개가 찢겨 땅에서 브레스
	private int pend = P_NONE;
	private int[] pendCells = new int[0];
	private int pendStep = -1;      //걷기: 새 가운데 칸
	private int pendDir = 0;        //날개: 밀어낼 쪽 (+1 아래, -1 위)
	private int[] pendFire = new int[0];  //불덩이가 떨어질 가운데 칸들

	private int fireCD = 3;
	private int recover = 0;
	private int backCount = 0;

	//브레스
	private int bStage = 0;      //0 없음, 1 들이마시는 중, 2 반대쪽으로 날아갈 차례, 3 고개를 돌리며 쓸어 내는 중
	private int bTurns = 0;
	private int bLeft = 0;
	private int[] bCells = new int[0];
	private int[] bWhen = new int[0];	//칸마다 몇 번째 갈래에 타는지 (0부터)
	private int bK = 1;          //갈래 수
	private int bDir = 1;        //+1 위에서 아래로, -1 아래에서 위로 쓸어 감
	private int bSlice = 0;      //다음에 태울 갈래
	private int[] bPillars = new int[0];

	//연타 뒤 숨 고르기
	private int combo = 0;
	//몰아치던 중인지 (적이 몸을 빼면 곧장 쫓지 않고 앞발을 뻗어 한 번 할퀴려 듦)
	private boolean engaged = false;
	private boolean resting = false, restWarned = false;

	private boolean breathWarned = false, warnedOnce = false;

	@Override
	protected boolean act() {
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()){
			fieldOfView = new boolean[Dungeon.level.length()];
		}
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		if (!awake){
			spend( TICK );
			return true;
		}
		ensureParts();

		if (bStage > 0) return breathAct();

		//비틀거림(30%만 받음): 세 번에 한 번 비틀거리며 예고해 둔 공격을 거둠 (예고가 끝난 칸을 치지 않게). 숨결 중에는 받지 않음
		paralysed = 0;	//마비·빙결 면역
		if (buff( Vertigo.class ) != null && Random.Int( 3 ) == 0){
			cancelPending();
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).stagger();
			if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "reel" ) );
			spend( TICK );
			return true;
		}

		if (wantBreath){
			startBreath();
			return true;
		}

		if (recover > 0){
			recover--;
			if (resting && sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).pant( true );
			spend( TICK );
			return true;
		}
		if (resting){
			resting = false;
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).pant( false );
		}

		if (pend != P_NONE && pendWait > 0){
			pendWait--;
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).hold( pend );
			spend( TICK );
			return true;
		}

		if (pend != P_NONE){
			int was = pend;
			resolve();
			//두세 번 몰아친 뒤에는 숨을 고름 (때릴 틈)
			if (combo >= comboLimit() && bStage == 0 && !wantBreath) startRest();
			//분노: 치고 나서 곧바로 다음 공격을 예고 (넘어뜨린 뒤에는 쉬어 줌)
			if (phase >= 4 && pend == P_NONE && !wantBreath && recover == 0 && was != P_TAIL && was != P_MOVE && was != P_SLAM){
				decide( false );
			}
			return true;
		}

		decide( true );
		return true;
	}

	private Char target(){
		Char h = Dungeon.hero;
		if (h != null && h.isAlive() && h.invisible <= 0 && fieldOfView[h.pos] && !shuns( h )) return h;
		Char best = null; int bd = Integer.MAX_VALUE;
		for (Char c : Actor.chars()){
			if (c == this || c instanceof Part || !c.isAlive()) continue;
			if (c.alignment == alignment || c.alignment == Alignment.NEUTRAL) continue;
			if (c.invisible > 0 || !fieldOfView[c.pos] || shuns( c )) continue;
			int d = Dungeon.level.distance( pos, c.pos );
			if (d < bd){ bd = d; best = c; }
		}
		return best;
	}

	//영웅이 붙은 자리
	private static final int Z_FAR = 0, Z_FRONT = 1, Z_CLAW = 2, Z_WING = 3, Z_BACK = 4, Z_INSIDE = 5;

	private int zone( int cell ){
		int dx = cell % W() - cx(), dy = cell / W() - cy();
		int m = Math.max( Math.abs( dx ), Math.abs( dy ) );
		if (m <= 2) return Z_INSIDE;
		if (m > 3) return Z_FAR;
		int fx = dx * facing;
		if (fx == 3) return Z_FRONT;
		if (fx == -3) return Z_BACK;
		return fx >= 0 ? Z_CLAW : Z_WING;
	}

	//앞쪽 기준 (fx: 앞으로 몇 칸, dy) → 칸
	private int rel( int fx, int dy ){
		return at( fx * facing, dy );
	}

	private void decide( boolean spendTurn ){
		Char t = target();
		if (t == null){
			if (spendTurn) spend( TICK );
			return;
		}
		enemy = t;
		int z = zone( t.pos );
		int hdy = t.pos / W() - cy();
		int hfx = (t.pos % W() - cx()) * facing;
		ArrayList<Integer> cells = new ArrayList<>();

		if (z != Z_BACK) backCount = 0;

		switch (z){
			case Z_FRONT: {
				//머리: 물기, 또는 고개를 내밀고 앞으로 곧게 불을 뿜는 '불꽃 혀' (지나간 자리가 잠시 탐)
				boolean tongue = Random.Int( phase >= 2 ? 2 : 3 ) == 0;
				if (tongue){
					int len = broken[BP_HEAD] ? 5 : 8;
					for (int fx = 3; fx <= len; fx++) cells.add( rel( fx, hdy ) );
					telegraph( P_TONGUE, cells, "tongue" );
				} else {
					for (int dy = hdy - 1; dy <= hdy + 1; dy++) if (dy >= -3 && dy <= 3) cells.add( rel( 3, dy ) );
					telegraph( P_BITE, cells, "bite" );
				}
				break;
			}
			case Z_CLAW: {
				int s = hdy > 0 ? 1 : -1;
				int from = broken[BP_CLAW] ? 0 : -1, to = broken[BP_CLAW] ? 2 : 3;
				pendDir = s;
				if (clawCount >= 2){
					//세 번째 할퀴기: 앞발에 불을 2턴 모았다가 불꽃 발톱 — 붙은 줄과 그 바깥 줄을 함께 그음
					for (int fx = from; fx <= to + 1; fx++){
						cells.add( rel( fx, 3 * s ) );
						cells.add( rel( fx, 4 * s ) );
					}
					while (cells.remove( (Integer) (-1) )) ;
					clawCount = 0;
					telegraph( P_FLAME_CLAW, cells, "flame_claw", 2 );
					chargeClaw( s );
					if (!flameClawWarned){
						flameClawWarned = true;
						GLog.w( Messages.get( this, "flame_claw_warn" ) );
					}
					break;
				}
				for (int fx = from; fx <= to; fx++) cells.add( rel( fx, 3 * s ) );
				telegraph( P_CLAW, cells, "claw" );
				break;
			}
			case Z_WING: {
				int s = hdy > 0 ? 1 : -1;
				for (int fx = -3; fx <= -1; fx++){
					cells.add( rel( fx, 3 * s ) );
					if (!broken[BP_WING]) cells.add( rel( fx, 4 * s ) );
				}
				pendDir = s;
				telegraph( P_WING, cells, "wing" );
				break;
			}
			case Z_BACK: {
				if (backCount >= 2){
					backCount = 0;
					telegraphTurn();
					break;
				}
				backCount++;
				int r = broken[BP_TAIL] ? 2 : 3;
				for (int dy = -r; dy <= r; dy++) cells.add( rel( -3, dy ) );
				telegraph( P_TAIL, cells, "tail" );
				break;
			}
			case Z_INSIDE: {
				//몸 안에 끼어든 적 (있을 수 없지만): 밀어냄
				shove( t, pos, true );
				break;
			}
			case Z_FAR: default: {
				int dist = Dungeon.level.distance( pos, t.pos );
				boolean wasEngaged = engaged;
				engaged = false;
				if (wasEngaged && aimReach( t )){
					//몰아치다가 적이 몸을 빼면 곧장 쫓아오지 않고 앞발을 뻗어 할퀴려 듦
				} else if (diveCD <= 0 && dist >= 9 && !broken[BP_WING] && aimDive( t )){
					//너무 멀어지면 날아올라 영웅 곁으로 빠르게 내리꽂음 (2턴 예고)
				} else if (slamCD <= 0 && hfx >= 4 && hfx <= 6 && Math.abs( hdy ) <= 2 && aimSlam( t )){
					//앞에서 조금 떨어져 있으면 몸을 일으켜 두 칸 앞으로 내려찍음
				} else if (fireCD <= 0 && dist >= 5){
					aimFireballs( t );
				} else if (hfx < -3){
					telegraphTurn();
				} else if (!aimStep( t )){
					if (fireCD <= 0) aimFireballs( t );
				}
				break;
			}
		}
		if (slamCD > 0) slamCD--;
		if (fireCD > 0) fireCD--;
		if (diveCD > 0) diveCD--;
		if (spendTurn) spend( TICK );
	}

	private void telegraph( int type, ArrayList<Integer> cells, String key ){
		telegraph( type, cells, key, 1 );
	}

	private void telegraph( int type, ArrayList<Integer> cells, String key, int turns ){
		ArrayList<Integer> ok = new ArrayList<>();
		for (int c : cells){
			if (c < 0 || c >= Dungeon.level.length() || inBody( c ) || ok.contains( c )) continue;
			if (Dungeon.level.solid[c] && !Dungeon.level.passable[c]) continue;
			ok.add( c );
		}
		guard( ok, turns );
		pend = type;
		pendWait = turns - 1;
		pendCells = toArray( ok );
		for (int c : pendCells) GameScene.targetedCell( c, WARN, turns );
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).windup( type );
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.WARNING, Messages.get( this, key ) );
		if (!warnedOnce){
			warnedOnce = true;
			GLog.w( Messages.get( this, "warn_first" ) );
		}
		Dungeon.hero.interrupt();
	}

	private void telegraphTurn(){
		pend = P_TURN;
		pendCells = new int[0];
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "turn" ) );
	}

	// ───── 피할 수 있는지 ─────
	//예고 칸 안의 영웅이 예고 턴 수만큼 걸어서 예고 밖으로 나갈 수 있는지
	private boolean escapable( int from, java.util.Collection<Integer> cells, int turns ){
		int len = Dungeon.level.length();
		int[] dist = new int[len];
		java.util.Arrays.fill( dist, -1 );
		ArrayList<Integer> q = new ArrayList<>();
		q.add( from ); dist[from] = 0;
		for (int qi = 0; qi < q.size(); qi++){
			int c = q.get( qi );
			if (dist[c] > 0 && !cells.contains( c )) return true;
			if (dist[c] >= turns) continue;
			for (int n : PathFinder.NEIGHBOURS8){
				int d = c + n;
				if (d < 0 || d >= len || dist[d] != -1) continue;
				if (Math.abs( d % W() - c % W() ) > 1) continue;
				if (!safeFloor( d ) || Actor.findChar( d ) != null) continue;
				dist[d] = dist[c] + 1;
				q.add( d );
			}
		}
		return false;
	}

	//영웅이 피할 수 없으면 영웅 곁 한 칸을 예고에서 빼서 숨을 자리를 남김
	private void guard( ArrayList<Integer> cells, int turns ){
		Char h = Dungeon.hero;
		if (h == null || !h.isAlive() || !cells.contains( h.pos )) return;
		if (escapable( h.pos, cells, turns )) return;
		int best = -1, bs = Integer.MIN_VALUE;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = h.pos + n;
			if (c < 0 || c >= Dungeon.level.length() || Math.abs( c % W() - h.pos % W() ) > 1) continue;
			if (!safeFloor( c ) || Actor.findChar( c ) != null) continue;
			int score = Dungeon.level.distance( c, pos ) * 4 + (cells.contains( c ) ? 0 : 100);
			if (score > bs){ bs = score; best = c; }
		}
		if (best != -1) cells.remove( (Integer) best );
	}

	//앞발 내려찍기: 몸을 일으켰다가 두 칸 앞으로 내려찍음 (2턴 예고). 짓밟히는 두 줄 + 앞쪽 한 줄 충격파(불붙은 금)
	private boolean aimSlam( Char t ){
		int newC = at( 2 * facing, 0 );
		if (newC == -1 || !fits( newC )) return false;
		ArrayList<Integer> cells = new ArrayList<>();
		for (int fx = 3; fx <= 5; fx++) for (int dy = -2; dy <= 2; dy++){
			int c = rel( fx, dy );
			if (c != -1) cells.add( c );
		}
		//영웅이 두 턴 안에 빠져나갈 수 없으면 쓰지 않음
		Char h = Dungeon.hero;
		if (h != null && cells.contains( h.pos ) && !escapable( h.pos, cells, 2 )) return false;
		pendStep = newC;
		telegraph( P_SLAM, cells, "slam", 2 );
		slamCD = 7;
		if (!slamWarned){
			slamWarned = true;
			GLog.w( Messages.get( this, "slam_warn" ) );
		}
		return true;
	}

	private boolean slamWarned = false;

	//뻗어 할퀴기: 몸에서 한두 칸 떨어진 적에게 (옆이면 그 줄과 안쪽 줄을 가로로, 앞이면 그 세로줄과 안쪽 세로줄을 위에서 아래로)
	//  앞발톱이 부서졌으면 한 줄·세 칸. 뒤쪽(꼬리 쪽)으로 달아난 적에게는 쓰지 않음
	private boolean aimReach( Char t ){
		int hdy = t.pos / W() - cy();
		int hfx = (t.pos % W() - cx()) * facing;
		int m = Math.max( Math.abs( hfx ), Math.abs( hdy ) );
		if (m < 4 || m > 5 || hfx < -2) return false;
		int half = broken[BP_CLAW] ? 1 : 2;
		ArrayList<Integer> cells = new ArrayList<>();
		if (hfx < 3 || Math.abs( hdy ) > Math.abs( hfx )){
			int s = hdy > 0 ? 1 : -1;
			for (int row : new int[]{ hdy, hdy - s }){
				if (Math.abs( row ) < 3 || (broken[BP_CLAW] && row != hdy)) continue;
				for (int fx = hfx - half; fx <= hfx + half; fx++){
					if (fx >= -2 && fx <= 6) cells.add( rel( fx, row ) );
				}
			}
			pendDir = s;
		} else {
			for (int col : new int[]{ hfx, hfx - 1 }){
				if (col < 3 || (broken[BP_CLAW] && col != hfx)) continue;
				for (int dy = hdy - half; dy <= hdy + half; dy++){
					if (Math.abs( dy ) <= 6) cells.add( rel( col, dy ) );
				}
			}
			pendDir = 0;
		}
		while (cells.remove( (Integer) (-1) )) ;
		if (cells.isEmpty()) return false;
		telegraph( P_REACH, cells, "claw" );
		return true;
	}

	//다가가기: 한 칸 옮길 곳과 새로 밟을 칸을 예고
	private boolean aimStep( Char t ){
		boolean[] ok = new boolean[Dungeon.level.length()];
		//영웅에게 가장 가까이 설 수 있는 자리를 목표로
		int goal = -1, gd = Integer.MAX_VALUE;
		for (int i = 0; i < ok.length; i++){
			ok[i] = fits( i );
			if (!ok[i]) continue;
			int d = Dungeon.level.distance( i, t.pos ) * 8 + Dungeon.level.distance( i, pos );
			if (d < gd){ gd = d; goal = i; }
		}
		ok[pos] = true;
		if (goal == -1 || goal == pos) return false;
		int step = PathFinder.getStep( pos, goal, ok );
		if (step == -1 || step == pos || !fits( step )) return false;
		ArrayList<Integer> cells = new ArrayList<>();
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			int c = at( step, dx, dy );
			if (c != -1 && !inBody( c )) cells.add( c );
		}
		Char h = Dungeon.hero;
		if (h != null && cells.contains( h.pos ) && !escapable( h.pos, cells, 1 )) return false;
		pendStep = step;
		pend = P_MOVE;
		pendWait = 0;
		pendCells = toArray( cells );
		for (int c : pendCells) GameScene.targetedCell( c, WARN, 1f );
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).windup( P_MOVE );
		return true;
	}

	//불씨탄: 떨어진 칸에서 네 방향으로 두 칸씩 불이 튀는 십자 (2단계부터 둘, 도전 모드는 셋). 대각선으로 피함
	private void aimFireballs( Char t ){
		ArrayList<Integer> centers = new ArrayList<>();
		centers.add( t.pos );
		int extra = (phase >= 2 ? 1 : 0) + (phase >= 2 && stronger() ? 1 : 0);
		for (int k = 0; k < extra; k++){
			ArrayList<Integer> cand = new ArrayList<>();
			for (int i = 0; i < Dungeon.level.length(); i++){
				int d = Dungeon.level.distance( i, t.pos );
				if (d < 2 || d > 4 || inBody( i ) || !Dungeon.level.passable[i]) continue;
				boolean near = false;
				for (int c : centers) if (Dungeon.level.distance( c, i ) < 3) near = true;
				if (!near) cand.add( i );
			}
			if (!cand.isEmpty()) centers.add( Random.element( cand ) );
		}
		HashSet<Integer> cells = new HashSet<>();
		for (int c : centers) cells.addAll( cross( c ) );
		ArrayList<Integer> list = new ArrayList<>( cells );
		pendFire = toArray( centers );
		telegraph( P_FIRE, list, "fireball" );
		fireCD = phase >= 3 ? 3 : 4;
	}

	private ArrayList<Integer> cross( int c ){
		ArrayList<Integer> out = new ArrayList<>();
		int w = W(), x = c % w, y = c / w;
		out.add( c );
		int[][] dirs = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
		for (int[] d : dirs){
			for (int k = 1; k <= 2; k++){
				int nx = x + d[0] * k, ny = y + d[1] * k;
				if (nx < 0 || ny < 0 || nx >= w || ny >= Dungeon.level.height()) break;
				int n = nx + ny * w;
				if (Dungeon.level.solid[n]) break;
				out.add( n );
			}
		}
		return out;
	}

	// ───── 예고한 공격이 들어옴 ─────

	private void resolve(){
		int type = pend;
		int[] cells = pendCells;
		pend = P_NONE;
		pendCells = new int[0];
		RedDragonSprite s = sprite instanceof RedDragonSprite ? (RedDragonSprite) sprite : null;
		spend( TICK );

		//근접 공격을 몇 번 이었는지 (걷기·몸 틀기·불씨탄이 끼면 끊김)
		if (type == P_CLAW) clawCount++;
		if (type == P_BITE || type == P_TONGUE || type == P_CLAW || type == P_WING || type == P_TAIL || type == P_SLAM || type == P_REACH || type == P_FLAME_CLAW){
			combo++;
		} else if (type == P_MOVE || type == P_TURN || type == P_FIRE){
			combo = 0;
		}
		//뻗어 할퀸 뒤에는 쫓아감 (계속 뻗어 할퀴지 않게)
		engaged = type != P_REACH && type != P_MOVE && type != P_TURN && type != P_FIRE && type != P_FLOOD;
		if (type == P_DIVE) combo = 0;

		switch (type){
			case P_TURN:
				facing = -facing;
				if (s != null) s.face( facing );
				return;
			case P_MOVE:
				doStep( cells );
				return;
			case P_FIRE:
				dropFireballs();
				return;
			case P_FLOOD:
				doFlood( cells );
				return;
			case P_SLAM:
				doSlam( cells );
				return;
			case P_DIVE:
				doDive( cells );
				return;
			case P_FLAME_CLAW:
				doFlameClaw( cells );
				return;
		}

		if (s != null) s.strike( type );
		Sample.INSTANCE.play( type == P_TONGUE ? Assets.Sounds.BURNING : Assets.Sounds.HIT_CRUSH, 1f, 0.7f );
		if (type == P_TAIL || type == P_WING) PixelScene.shake( 2, 0.3f );
		strikeFx( type, cells );

		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			switch (type){
				case P_BITE: {
					int dmg = phys( ch, 34, 50 );
					if (broken[BP_HEAD]) dmg = Math.round( dmg * 0.7f );
					ch.damage( dmg, this );
					if (ch.isAlive()) Buff.affect( ch, Bleeding.class ).set( 8 );
					ember( ch );
					break;
				}
				case P_TONGUE: {
					int dmg = scale( Random.NormalIntRange( 22, 32 ) );
					ch.damage( dmg, new DragonFire() );
					if (ch.isAlive() && !ch.isImmune( Burning.class )) Buff.affect( ch, Burning.class ).reignite( ch, 5f );
					break;
				}
				case P_CLAW: case P_REACH:
					ch.damage( phys( ch, 28, 40 ), this );
					ember( ch );
					break;
				case P_WING:
					ch.damage( phys( ch, 18, 26 ), this );
					ember( ch );
					if (ch.isAlive()) knockback( ch, pendDir * W(), broken[BP_WING] ? 1 : (phase >= 4 ? 3 : 2) );
					break;
				case P_TAIL:
					ch.damage( phys( ch, 18, 28 ), this );
					ember( ch );
					if (ch.isAlive() && !broken[BP_TAIL]){
						Buff.prolong( ch, Paralysis.class, 1f );
						recover = 1;
					}
					break;
			}
			afterHit( ch, type == P_TONGUE ? "fire_kill" : "kill" );
		}
		if (type == P_TONGUE){
			//불꽃 혀가 지나간 줄은 잠시 탐
			for (int c : cells){
				if (!Dungeon.level.solid[c] && !Dungeon.level.pit[c] && Dungeon.level.map[c] != Terrain.WATER){
					GameScene.add( Blob.seed( c, 3, DragonFlame.class ) );
				}
			}
		}
	}

	//근접 공격·패턴에 묻어나는 용의 불길: 연소와 따로 작은 화염 피해
	private void ember( Char ch ){
		if (ch == null || !ch.isAlive() || ch.isImmune( Burning.class )) return;
		ch.damage( scale( Random.NormalIntRange( 3, 7 ) ), new DragonFire() );
		DragonFlameBurst.small( ch.pos, 0.05f );
	}

	// ───── 연타 뒤 숨 고르기 ─────
	//1단계는 두 번, 그다음은 세 번(도전 모드 분노는 네 번) 몰아친 뒤 숨을 고름. 1·2단계는 2턴, 3·4단계는 1턴

	private int comboLimit(){
		if (phase <= 1) return 2;
		return (phase >= 4 && stronger()) ? 4 : 3;
	}

	private void startRest(){
		combo = 0;
		engaged = false;
		recover = Math.max( recover, phase <= 2 ? 2 : 1 );
		resting = true;
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).pant( true );
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "rest" ) );
		if (!restWarned){
			restWarned = true;
			GLog.p( Messages.get( this, "rest_first" ) );
		}
	}

	//공격마다 전용 이펙트 (맞든 빗나가든 예고한 자리 전체에)
	private void strikeFx( int type, int[] cells ){
		boolean flip = facing < 0;
		int w = W();
		if (cells.length > 0 && (type == P_CLAW || type == P_TAIL)){
			//할퀴기: 발톱 세 개가 줄 전체를 뒤에서 앞으로 긋고 불티 섞인 자국이 남음 / 꼬리: 세로 줄 전체를 위에서 아래로 휩씀
			int lo = cells[0], hi = cells[0];
			for (int c : cells){
				int k = type == P_CLAW ? (c % w) : (c / w);
				if (k < (type == P_CLAW ? lo % w : lo / w)) lo = c;
				if (k > (type == P_CLAW ? hi % w : hi / w)) hi = c;
			}
			if (type == P_CLAW) DragonSwipe.claw( lo, hi, flip, pendDir < 0, 0.02f );
			else DragonSwipe.tail( lo, hi, flip, 0.04f );
		}
		if (cells.length > 0 && type == P_REACH){
			//뻗어 할퀴기: 줄(옆은 가로, 앞은 세로)마다 발톱 세 개가 그어짐
			HashSet<Integer> lines = new HashSet<>();
			for (int c : cells) lines.add( pendDir != 0 ? c / w : c % w );
			for (int line : lines){
				int lo = -1, hi = -1;
				for (int c : cells){
					if ((pendDir != 0 ? c / w : c % w) != line) continue;
					int k = pendDir != 0 ? c % w : c / w;
					if (lo == -1 || k < (pendDir != 0 ? lo % w : lo / w)) lo = c;
					if (hi == -1 || k > (pendDir != 0 ? hi % w : hi / w)) hi = c;
				}
				if (pendDir != 0) DragonSwipe.claw( lo, hi, flip, pendDir < 0, 0.02f );
				else DragonSwipe.clawDown( lo, hi, flip, 0.02f );
			}
		}
		if (type == P_TONGUE && sprite instanceof RedDragonSprite && sprite.visible){
			DragonBreathJet.fire( ((RedDragonSprite) sprite).mouthPoint(), cells, 0.35f, 90f, true );
		}
		for (int c : cells){
			int fx = (c % w - cx()) * facing;
			int dy = c / w - cy();
			switch (type){
				case P_BITE:   DragonFx.show( DragonFx.BITE, c, flip, false, 0.05f ); break;
				//앞발: 큰 휩쓸기에 더해 칸마다 불똥
				case P_CLAW: case P_REACH:
					if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).start( DragonFlameParticle.SPARK, 0.03f, 3 );
					break;
				//날개: 밀어내는 쪽으로 바람
				case P_WING:   DragonFx.show( DragonFx.WIND, c, flip, pendDir > 0, 0.02f * Math.abs( fx ) ); break;
				//꼬리: 위에서 아래로 휩씀
				case P_TAIL:   DragonFx.show( DragonFx.TAIL, c, !flip, false, (dy + 3) * 0.035f ); break;
				//불꽃 혀: 불줄기(DragonBreathJet)가 칸마다 불길을 피움
				case P_TONGUE: break;
			}
		}
	}

	public static class DragonFire {}

	private boolean foe( Char ch ){
		return ch != null && ch != this && !(ch instanceof Part) && ch.isAlive()
				&& ch.alignment != alignment && ch.alignment != Alignment.NEUTRAL;
	}

	private int scale( int dmg ){
		if (phase >= 4) dmg = Math.round( dmg * 1.2f );
		if (buff( Weakness.class ) != null) dmg = Math.round( dmg * 0.67f );
		if (stronger()) dmg = Math.round( dmg * 1.15f );
		return dmg;
	}

	private int phys( Char ch, int lo, int hi ){
		return Math.max( 0, scale( Random.NormalIntRange( lo, hi ) ) - ch.drRoll() );
	}

	private void afterHit( Char ch, String killKey ){
		if (ch.isAlive() && corrupted()) Buff.prolong( ch, Blight.class, Blight.DURATION );
		if (ch.sprite != null) ch.sprite.flash();
		if (ch == Dungeon.hero){
			if (Statistics.bossScores.length > 4) Statistics.bossScores[4] -= 100;
			Dungeon.hero.interrupt();
			if (!ch.isAlive()){
				Dungeon.fail( this );
				GLog.n( Messages.get( this, killKey ) );
			}
		}
	}

	//밀려남 (step: 한 칸 옮길 때 더하는 값): 벽·기둥에 부딪히면 추가 피해, 용암으로 밀리면 용암에 빠짐
	private void knockback( Char ch, int step, int power ){
		if (Char.hasProp( ch, Property.IMMOVABLE ) || ch.rooted) return;
		int w = W();
		int cur = ch.pos;
		boolean hitWall = false;
		for (int i = 0; i < power; i++){
			int nx = cur + step;
			if (Math.abs( step ) == 1 && nx / w != cur / w) { hitWall = true; break; }
			if (nx < 0 || nx >= Dungeon.level.length()) { hitWall = true; break; }
			if (Dungeon.level.solid[nx] || (!Dungeon.level.passable[nx] && !Dungeon.level.pit[nx])
					|| Actor.findChar( nx ) != null || inBody( nx )){
				hitWall = true;
				break;
			}
			cur = nx;
			if (Dungeon.level.pit[nx]) break;	//용암에 빠지면 거기서 멈춤
		}
		if (hitWall && ch.isAlive()){
			ch.damage( Random.NormalIntRange( 6, 12 ), this );
			if (ch.sprite != null && ch.sprite.visible) CellEmitter.get( ch.pos ).burst( Speck.factory( Speck.ROCK ), 4 );
		}
		if (cur != ch.pos && ch.isAlive()) pushTo( ch, cur );
	}

	private void pushTo( final Char ch, final int to ){
		final int from = ch.pos;
		ch.pos = to;
		if (ch.sprite != null){
			Actor.add( new Pushing( ch, from, to, new Callback() {
				@Override
				public void call() {
					Dungeon.level.occupyCell( ch );
					if (ch == Dungeon.hero){
						Dungeon.observe();
						GameScene.updateFog();
					}
				}
			} ) );
		} else {
			Dungeon.level.occupyCell( ch );
		}
	}

	//몸에 깔린 캐릭터를 몸 밖 가까운 빈칸으로 (짓밟힘)
	private boolean shove( Char ch, int center, boolean hurt ){
		return shove( ch, center, hurt, 20, 30 );
	}

	private boolean shove( Char ch, int center, boolean hurt, int lo, int hi ){
		int best = -1, bd = Integer.MAX_VALUE;
		int w = W();
		int px = ch.pos % w, py = ch.pos / w;
		int cxx = center % w, cyy = center / w;
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (inBody( center, i )) continue;
			if (!Dungeon.level.passable[i] || Dungeon.level.solid[i] || Actor.findChar( i ) != null) continue;
			if (Dungeon.level instanceof DragonBossLevel && ((DragonBossLevel) Dungeon.level).lava[i]) continue;
			int d = Dungeon.level.distance( ch.pos, i );
			if (d > 4) continue;
			//몸 가운데에서 멀어지는 쪽을 조금 더 좋게
			int away = Math.abs( i % w - cxx ) + Math.abs( i / w - cyy ) - (Math.abs( px - cxx ) + Math.abs( py - cyy ));
			int score = d * 4 - away;
			if (score < bd){ bd = score; best = i; }
		}
		if (best == -1) return false;
		if (hurt && foe( ch )){
			ch.damage( phys( ch, lo, hi ), this );
			ember( ch );
			afterHit( ch, "kill" );
		}
		if (ch.isAlive()) pushTo( ch, best );
		return true;
	}

	//한 칸 걸음: 새로 밟는 칸의 적은 짓밟혀 밀려남
	private void doStep( int[] cells ){
		int step = pendStep;
		pendStep = -1;
		if (step == -1 || !fits( step )) return;
		int newC = step;
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (ch == null || ch == this || ch instanceof Part) continue;
			if (!shove( ch, newC, true )){
				return;		//밀어낼 곳이 없으면 이번에는 못 감
			}
		}
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			Char ch = Actor.findChar( at( newC, dx, dy ) );
			if (ch != null && ch != this && !(ch instanceof Part)) return;
		}
		relocate( newC, true );
		if (Dungeon.level.heroFOV[pos]){
			PixelScene.shake( 1.5f, 0.25f );
			Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.5f, 0.6f );
		}
		//발 디딘 자리에 짐이 있으면 그대로 둠 (날지만 땅에 서 있는 큰 몸)
	}

	//앞발 내려찍기: 짓밟히는 두 줄은 큰 피해와 함께 밀려나고, 앞쪽 한 줄은 충격파(피해 + 한 칸 밀림 + 불붙은 금)
	private void doSlam( int[] cells ){
		int newC = pendStep;
		pendStep = -1;
		int w = W();
		ArrayList<Integer> lead = new ArrayList<>(), shock = new ArrayList<>();
		for (int c : cells){
			int fx = (c % w - cx()) * facing;
			if (fx >= 5) shock.add( c ); else lead.add( c );
		}
		boolean move = newC != -1 && fits( newC );
		if (move){
			for (int c : lead){
				Char ch = Actor.findChar( c );
				if (ch == null || ch == this || ch instanceof Part) continue;
				if (!shove( ch, newC, true, 30, 42 )) { move = false; break; }
			}
			if (move){
				for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
					Char ch = Actor.findChar( at( newC, dx, dy ) );
					if (ch != null && ch != this && !(ch instanceof Part)) move = false;
				}
			}
		}
		if (move){
			int from = pos;
			pos = newC;
			placeParts();
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).lunge( from, newC );
		} else if (sprite instanceof RedDragonSprite){
			((RedDragonSprite) sprite).strike( P_SLAM );
		}
		PixelScene.shake( 4, 0.6f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.6f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		for (int c : cells) DragonFx.show( DragonFx.SLAM, c, false, false, 0.12f + Random.Float( 0.08f ) );
		for (int c : shock){
			Char ch = Actor.findChar( c );
			if (foe( ch )){
				ch.damage( phys( ch, 22, 32 ), this );
				ember( ch );
				if (ch.isAlive()) knockback( ch, facing, 1 );
				afterHit( ch, "kill" );
			}
			if (!Dungeon.level.solid[c] && !Dungeon.level.pit[c] && Dungeon.level.map[c] != Terrain.WATER && Random.Int( 2 ) == 0){
				GameScene.add( Blob.seed( c, 2, DragonFlame.class ) );
			}
		}
	}

	// ───── 불꽃 발톱 (12-20 밤 2) ─────
	//붙어 있는 동안 세 번째 할퀴기: 앞발을 치켜든 채 2턴 동안 발톱에 불을 모음(발톱 자리에 불티가 몰려듦)
	private boolean flameClawWarned = false;

	private void chargeClaw( int s ){
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).chargeClaw();
		for (int fx = 0; fx <= 2; fx++){
			int c = rel( fx, 2 * s );
			if (c != -1 && Dungeon.level.heroFOV[c]){
				CellEmitter.get( c ).start( DragonFlameParticle.TILE, 0.06f, 24 );
				CellEmitter.get( c ).start( DragonFlameParticle.SPARK, 0.12f, 10 );
			}
		}
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.6f );
	}

	//불꽃 발톱: 두 줄을 불타는 발톱 세 개가 긋고, 지나간 자리가 탐. 큰 피해 + 화상 + 바깥으로 한 칸 밀림
	private void doFlameClaw( int[] cells ){
		RedDragonSprite s = sprite instanceof RedDragonSprite ? (RedDragonSprite) sprite : null;
		if (s != null) s.strike( P_CLAW );
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 1f, 0.6f );
		PixelScene.shake( 3, 0.4f );
		int w = W();
		boolean flip = facing < 0;
		//줄마다 발톱 휩쓸기
		HashSet<Integer> rows = new HashSet<>();
		for (int c : cells) rows.add( c / w );
		for (int row : rows){
			int lo = -1, hi = -1;
			for (int c : cells){
				if (c / w != row) continue;
				if (lo == -1 || c % w < lo % w) lo = c;
				if (hi == -1 || c % w > hi % w) hi = c;
			}
			if (lo != -1) DragonSwipe.claw( lo, hi, flip, pendDir < 0, 0.02f );
		}
		for (int c : cells){
			int fx = (c % w - cx()) * facing;
			DragonFlameBurst.show( c, 0.05f + 0.04f * (fx + 1) );
			Char ch = Actor.findChar( c );
			if (foe( ch )){
				ch.damage( phys( ch, 34, 48 ), this );
				if (ch.isAlive() && !ch.isImmune( Burning.class )){
					ch.damage( scale( Random.NormalIntRange( 8, 14 ) ), new DragonFire() );
					if (ch.isAlive()) Buff.affect( ch, Burning.class ).reignite( ch, 6f );
				}
				if (ch.isAlive()) knockback( ch, pendDir * w, 1 );
				afterHit( ch, "fire_kill" );
			}
			if (!Dungeon.level.solid[c] && !Dungeon.level.pit[c] && Dungeon.level.map[c] != Terrain.WATER){
				GameScene.add( Blob.seed( c, 4, DragonFlame.class ) );
			}
		}
	}

	// ───── 강습 (12-20 밤) ─────
	//영웅이 너무 멀어지면 날아올라(2턴 동안 맞지 않음) 영웅 곁에 내리꽂음.
	//내려앉을 5x5 자리와 그 둘레 한 줄(충격파)을 2턴 예고 — 영웅은 내려앉을 자리 바로 곁(둘레 줄)에 있도록 고르므로
	//한 칸만 물러나면 피함. 날개가 찢기면 쓰지 않음
	private boolean aimDive( Char t ){
		int w = W();
		int tx = t.pos % w, ty = t.pos / w;
		int best = -1, bs = Integer.MAX_VALUE;
		for (int dy = -3; dy <= 3; dy++) for (int dx = -3; dx <= 3; dx++){
			if (Math.max( Math.abs( dx ), Math.abs( dy ) ) != 3) continue;
			int L = at( t.pos, -dx, -dy );		//영웅이 몸 둘레 (dx,dy) 자리에 오게
			if (L == -1 || !fits( L )) continue;
			boolean blocked = false;
			for (int ey = -2; ey <= 2 && !blocked; ey++) for (int ex = -2; ex <= 2 && !blocked; ex++){
				Char ch = Actor.findChar( at( L, ex, ey ) );
				if (ch != null && ch != this && !(ch instanceof Part) && ch.alignment != Alignment.ALLY) blocked = true;
			}
			if (blocked) continue;
			//영웅이 몸 앞(머리 쪽)에 오고, 지금 자리에서 가까운 곳을 좋게
			int score = Dungeon.level.distance( L, pos ) * 2 + (Math.abs( dx ) == 3 && Math.abs( dy ) <= 1 ? 0 : 12);
			if (score < bs){ bs = score; best = L; }
		}
		if (best == -1) return false;
		ArrayList<Integer> cells = new ArrayList<>();
		for (int dy = -3; dy <= 3; dy++) for (int dx = -3; dx <= 3; dx++){
			int c = at( best, dx, dy );
			if (c != -1) cells.add( c );
		}
		Char h = Dungeon.hero;
		if (h != null && cells.contains( h.pos ) && !escapable( h.pos, cells, 2 )) return false;
		pendStep = best;
		diving = true;
		telegraph( P_DIVE, cells, "dive", 2 );
		diveCD = stronger() ? 7 : 9;
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).soar();
		if (!diveWarned){
			diveWarned = true;
			GLog.w( Messages.get( this, "dive_warn" ) );
		}
		return true;
	}

	private boolean diveWarned = false;

	private void doDive( int[] cells ){
		int L = pendStep;
		pendStep = -1;
		diving = false;
		recover = 1;	//내려앉고 한 턴 숨을 고름
		if (L == -1 || !fits( L )){
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).settle();
			return;
		}
		//내려앉을 자리의 캐릭터는 짓밟혀 밀려남 (동료 포함, 밀어낼 곳이 없으면 제자리에 내려앉음)
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			Char ch = Actor.findChar( at( L, dx, dy ) );
			if (ch == null || ch == this || ch instanceof Part) continue;
			if (!shove( ch, L, true, 30, 42 )){
				if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).settle();
				return;
			}
		}
		Char h = Dungeon.hero;
		int from = pos;
		pos = L;
		placeParts();
		if (h != null) facing = h.pos % W() >= cx() ? 1 : -1;
		if (sprite instanceof RedDragonSprite){
			((RedDragonSprite) sprite).dive( from, L, facing );
			((RedDragonSprite) sprite).face( facing );
		}
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.55f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 0.7f );
		//둘레 한 줄: 충격파 (피해 + 한 칸 밀림 + 튀는 불길)
		int w = W();
		for (int c : cells){
			if (inBody( c )) continue;
			float delay = 0.3f + 0.03f * Dungeon.level.distance( c, L );
			DragonFx.show( DragonFx.SLAM, c, false, false, delay );
			if (Random.Int( 3 ) == 0) DragonFlameBurst.small( c, delay + 0.05f );
			Char ch = Actor.findChar( c );
			if (foe( ch )){
				ch.damage( phys( ch, 26, 38 ), this );
				ember( ch );
				if (ch.isAlive()){
					int sx = Integer.signum( c % w - L % w ), sy = Integer.signum( c / w - L / w );
					knockback( ch, sx + sy * w, 1 );
				}
				afterHit( ch, "kill" );
			}
			if (!Dungeon.level.solid[c] && !Dungeon.level.pit[c] && Dungeon.level.map[c] != Terrain.WATER && Random.Int( 4 ) == 0){
				GameScene.add( Blob.seed( c, 2, DragonFlame.class ) );
			}
		}
	}

	//예고해 둔 공격을 거둠 (마비·비틀거림)
	private void cancelPending(){
		if (pend == P_NONE) return;
		if (pend == P_DIVE){
			diving = false;
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).settle();
		}
		pend = P_NONE;
		pendCells = new int[0];
		pendFire = new int[0];
		pendStep = -1;
		pendWait = 0;
		combo = 0;
	}

	private void dropFireballs(){
		final int[] centers = pendFire;
		pendFire = new int[0];
		final int mouth = mouthCell();
		RedDragonSprite s = sprite instanceof RedDragonSprite ? (RedDragonSprite) sprite : null;
		if (s != null) s.strike( P_FIRE );
		com.watabou.utils.PointF mp = s != null ? s.mouthPoint() : null;
		for (final int c : centers){
			boolean seen = Dungeon.level.heroFOV[c] || Dungeon.level.heroFOV[mouth];
			if (seen && mp != null) DragonFireball.launch( mp, c, 0 );
		}
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		for (int c : centers){
			float land = mp != null ? DragonFireball.flightTime( mp, c ) : 0.3f;
			ArrayList<Integer> area = cross( c );
			for (int a : area){
				if (a != c) DragonFlameBurst.show( a, 3, 2, 1f, land + 0.06f * Dungeon.level.distance( a, c ) );
				if (a < 0 || a >= Dungeon.level.length()) continue;
				Char ch = Actor.findChar( a );
				if (foe( ch )){
					int dmg = scale( Random.NormalIntRange( 24, 36 ) );
					if (a != c) dmg = Math.round( dmg * 0.7f );
					ch.damage( dmg, new DragonFire() );
					if (ch.isAlive() && !ch.isImmune( Burning.class )) Buff.affect( ch, Burning.class ).reignite( ch, 4f );
					afterHit( ch, "fire_kill" );
				}
				if (!Dungeon.level.solid[a] && !Dungeon.level.pit[a] && Dungeon.level.map[a] != Terrain.WATER && !inBody( a )){
					GameScene.add( Blob.seed( a, phase >= 4 ? 5 : 3, DragonFlame.class ) );
				}
			}
		}
		if (Dungeon.level.heroFOV[centers.length > 0 ? centers[0] : pos]) PixelScene.shake( 1, 0.3f );
	}

	private int mouthCell(){
		int m = rel( 3, -1 );
		return m == -1 ? pos : m;
	}

	// ───── 용암 넘침 (2·4단계) ─────

	private void aimFlood( int count ){
		if (!(Dungeon.level instanceof DragonBossLevel)) return;
		ArrayList<Integer> cand = ((DragonBossLevel) Dungeon.level).floodCandidates();
		ArrayList<Integer> pick = new ArrayList<>();
		Random.shuffle( cand );
		for (int c : cand){
			if (pick.size() >= count) break;
			if (inBody( c )) continue;
			pick.add( c );
			//이웃 칸도 함께 (짧은 줄로 넘침)
			for (int n : PathFinder.NEIGHBOURS4){
				int d = c + n;
				if (pick.size() < count && cand.contains( d ) && !pick.contains( d ) && !inBody( d )) pick.add( d );
			}
		}
		if (pick.isEmpty()) return;
		pend = P_FLOOD;
		pendCells = toArray( pick );
		for (int c : pendCells) GameScene.targetedCell( c, WARN, 1f );
		GLog.w( Messages.get( this, "flood" ) );
		Dungeon.hero.interrupt();
	}

	private void doFlood( int[] cells ){
		if (!(Dungeon.level instanceof DragonBossLevel)) return;
		DragonBossLevel lv = (DragonBossLevel) Dungeon.level;
		for (int c : cells) lv.flood( c );
		GameScene.updateMap();
		Dungeon.observe();
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (ch != null && ch != this && !(ch instanceof Part) && !ch.flying) lv.occupyCell( ch );
		}
	}

	// ───── 브레스 ─────

	private void startBreath(){
		wantBreath = false;
		breathsDone++;
		if (diving){
			diving = false;
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).settle();
		}
		bLeft = breathsDone >= 3 ? 2 : 1;
		pend = P_NONE;
		pendCells = new int[0];
		pendWait = 0;
		combo = 0;
		engaged = false;
		recover = 0;
		if (resting){
			resting = false;
			if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).pant( false );
		}
		Char h = Dungeon.hero;
		if (broken[BP_WING]){
			//날개가 찢겨 날아오르지 못함: 그 자리에서 영웅 쪽으로 몸을 틀고 숨을 들이마심 (이때는 맞음)
			breatheHere( h );
			spend( TICK );
			return;
		}
		grounded = false;
		boolean right = h != null && h.pos % W() < DragonBossLevel.NEST_X;	//영웅에게서 먼 쪽 끝
		flyToPerch( right );
		spend( TICK );
	}

	private void breatheHere( Char h ){
		grounded = true;
		if (h != null) facing = h.pos % W() >= cx() ? 1 : -1;
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).face( facing );
		aimBreath();
		bStage = 1;
		bTurns = 2;
	}

	private void flyToPerch( boolean right ){
		int perch = (right ? DragonBossLevel.PERCH_R : DragonBossLevel.PERCH_L) + DragonBossLevel.PERCH_Y * W();
		int from = pos;
		//앉을 자리에 있는 캐릭터는 밀려남 (짓밟지는 않음)
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			Char ch = Actor.findChar( at( perch, dx, dy ) );
			if (ch != null && ch != this && !(ch instanceof Part)) shove( ch, perch, false );
		}
		facing = right ? -1 : 1;
		pos = perch;
		placeParts();
		if (sprite instanceof RedDragonSprite){
			((RedDragonSprite) sprite).flyTo( from, perch, facing );
		}
		Sample.INSTANCE.play( Assets.Sounds.PUFF, 1f, 0.6f );
		aimBreath();
		bStage = 1;
		bTurns = 2;
	}

	//쓸어 낼 부채꼴을 갈래로 나눔. 기둥 뒤 그늘은 빠짐
	//  들이마시는 2턴 동안 쓸어 낼 자리 전체가 어둡게, 첫 갈래가 밝게 표시됨
	private static final int DIM = 0x7A2410;

	private void aimBreath(){
		int w = W();
		int mouth = mouthCell();
		int mx = mouth % w, my = mouth / w;
		int range = stronger() ? 26 : 22;
		int K = stronger() ? 6 : 5;
		double span = Math.toRadians( stronger() ? 46 : 42 );
		ArrayList<Integer> cells = new ArrayList<>(), geo = new ArrayList<>();
		HashSet<Integer> pillars = new HashSet<>();
		DragonBossLevel lv = Dungeon.level instanceof DragonBossLevel ? (DragonBossLevel) Dungeon.level : null;
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (inBody( i )) continue;
			if (lv != null && !lv.inArena( i )) continue;
			if (Dungeon.level.solid[i]) continue;
			int fx = (i % w - mx) * facing;
			int dy = i / w - my;
			if (fx < 0 || fx > range) continue;
			double ang;
			if (fx == 0){
				if (Math.abs( dy ) > 1) continue;
				ang = dy * 0.1;
			} else {
				ang = Math.atan2( dy, fx );
				if (Math.abs( ang ) > span) continue;
			}
			if (i != mouth){
				Ballistica b = new Ballistica( mouth, i, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
				if (b.collisionPos == null || b.collisionPos != i){
					//막은 기둥
					if (b.collisionPos != null && b.dist + 1 < b.path.size()){
						int p = b.path.get( b.dist + 1 );
						if (lv != null && lv.isPillar( p )) pillars.add( p );
					}
					continue;
				}
			}
			int g = (int) Math.floor( (ang + span) / (2 * span / K) );
			cells.add( i );
			geo.add( Math.max( 0, Math.min( K - 1, g ) ) );
		}
		//영웅이 있는 쪽 끝부터 쓸기 시작함
		bDir = 1;
		Char h = Dungeon.hero;
		if (h != null){
			int hfx = (h.pos % w - mx) * facing, hdy = h.pos / w - my;
			bDir = Math.atan2( hdy, Math.max( 1, hfx ) ) <= 0 ? 1 : -1;
		}
		bK = K;
		bSlice = 0;
		bCells = toArray( cells );
		bWhen = new int[bCells.length];
		for (int k = 0; k < bCells.length; k++) bWhen[k] = bDir > 0 ? geo.get( k ) : K - 1 - geo.get( k );
		bPillars = toArray( new ArrayList<>( pillars ) );
		guardSweep();

		for (int k = 0; k < bCells.length; k++){
			GameScene.targetedCell( bCells[k], bWhen[k] == 0 ? WARN : DIM, 2 + bWhen[k] );
		}
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).inhale();
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "inhale" ) );
		if (!breathWarned){
			breathWarned = true;
			GLog.w( Messages.get( this, "breath_warn" ) );
		} else {
			GLog.w( Messages.get( this, "breath_again" ) );
		}
		Dungeon.hero.interrupt();
	}

	//영웅이 어떻게 움직여도 쓸기를 피할 수 없으면, 영웅 곁 두 칸 안에 그늘을 하나 남김
	//  (영웅은 한 턴에 한 칸. 들이마시는 2턴 뒤부터 한 턴에 한 갈래씩 탐. 금빛 샘은 반만 다치니 피할 곳으로 셈)
	private void guardSweep(){
		Char h = Dungeon.hero;
		if (h == null || !h.isAlive() || bCells.length == 0) return;
		if (sweepSurvivable( h.pos )) return;
		int w = W();
		int mouth = mouthCell();
		int best = -1, bd = Integer.MIN_VALUE;
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (Dungeon.level.distance( i, h.pos ) > 2 || !safeFloor( i )) continue;
			Char c = Actor.findChar( i );
			if (c != null && c != h) continue;
			int far = Dungeon.level.distance( i, mouth ) * 2 - Dungeon.level.distance( i, h.pos );
			if (far > bd){ bd = far; best = i; }
		}
		if (best == -1) return;
		HashSet<Integer> drop = new HashSet<>();
		drop.add( best );
		for (int n : PathFinder.NEIGHBOURS8){
			int c = best + n;
			if (c >= 0 && c < Dungeon.level.length() && Math.abs( c % w - best % w ) <= 1) drop.add( c );
		}
		ArrayList<Integer> nc = new ArrayList<>(), nw = new ArrayList<>();
		for (int k = 0; k < bCells.length; k++){
			if (drop.contains( bCells[k] )) continue;
			nc.add( bCells[k] );
			nw.add( bWhen[k] );
		}
		bCells = toArray( nc );
		bWhen = toArray( nw );
	}

	private boolean sweepSurvivable( int from ){
		int len = Dungeon.level.length(), w = W();
		int[] when = new int[len];
		java.util.Arrays.fill( when, -1 );
		for (int k = 0; k < bCells.length; k++) when[bCells[k]] = bWhen[k];
		boolean[] cur = new boolean[len];
		cur[from] = true;
		int T = 2 + bK;
		for (int m = 1; m <= T; m++){
			boolean[] nxt = new boolean[len];
			boolean any = false;
			for (int c = 0; c < len; c++){
				if (!cur[c]) continue;
				nxt[c] = true;
				for (int n : PathFinder.NEIGHBOURS8){
					int d = c + n;
					if (d < 0 || d >= len || Math.abs( d % w - c % w ) > 1) continue;
					if (!safeFloor( d )) continue;
					Char ch = Actor.findChar( d );
					if (ch != null && ch != Dungeon.hero) continue;
					nxt[d] = true;
				}
			}
			int k = m - 2;
			for (int c = 0; c < len; c++){
				if (!nxt[c]) continue;
				if (k >= 0 && when[c] == k && Dungeon.level.map[c] != Terrain.WATER) nxt[c] = false;
				else any = true;
			}
			if (!any) return false;
			cur = nxt;
		}
		return true;
	}

	//갈래 k 의 칸들
	private int[] sliceCells( int k ){
		ArrayList<Integer> out = new ArrayList<>();
		for (int i = 0; i < bCells.length; i++) if (bWhen[i] == k) out.add( bCells[i] );
		return toArray( out );
	}

	//갈래 k 를 겨눌 때의 고개 단계 (0 위 … 6 아래)
	private int slicePitch( int k ){
		int g = bDir > 0 ? k : bK - 1 - k;
		double c = -1 + (g + 0.5) * 2.0 / bK;
		return Math.max( 0, Math.min( RedDragonSprite.PITCHES - 1, (int) Math.round( c * 3.6 ) + 3 ) );
	}

	private boolean safeFloor( int c ){
		if (c < 0 || c >= Dungeon.level.length() || inBody( c )) return false;
		if (!Dungeon.level.passable[c] || Dungeon.level.solid[c]) return false;
		if (Dungeon.level instanceof DragonBossLevel && ((DragonBossLevel) Dungeon.level).lava[c]) return false;
		return true;
	}

	private boolean breathAct(){
		if (bStage == 2){
			if (grounded){
				//날개가 찢겼으면 반대쪽으로 몸을 틀어 다시 들이마심
				facing = -facing;
				if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).face( facing );
				aimBreath();
				bStage = 1;
				bTurns = 2;
			} else {
				//반대쪽 끝으로 날아가 다시 들이마심
				boolean right = cx() < DragonBossLevel.NEST_X;
				flyToPerch( right );
			}
			spend( TICK );
			return true;
		}
		if (bStage == 1){
			if (bTurns > 1){
				bTurns--;
				if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).inhaleMore();
				spend( TICK );
				return true;
			}
			bStage = 3;
			bSlice = 0;
		}
		//고개를 돌리며 한 갈래씩 태움. 다음 갈래는 한 턴 앞서 밝게 표시
		fireSlice( bSlice );
		bSlice++;
		if (bSlice < bK){
			for (int c : sliceCells( bSlice )) GameScene.targetedCell( c, WARN, 1f );
			spend( TICK );
			return true;
		}
		spend( TICK );
		endSweep();
		return true;
	}

	private void fireSlice( int k ){
		int[] cells = sliceCells( k );
		RedDragonSprite s = sprite instanceof RedDragonSprite ? (RedDragonSprite) sprite : null;
		if (s != null) s.sweep( slicePitch( k ), cells );
		if (k == 0){
			GameScene.flash( 0x662200 );
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.6f );
		}
		PixelScene.shake( 2.2f, 0.45f );
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, Random.Float( 0.55f, 0.7f ) );
		int fireAmt = phase >= 3 ? 5 : 3;
		for (int c : cells){
			Char ch = Actor.findChar( c );
			boolean water = Dungeon.level.map[c] == Terrain.WATER;
			if (foe( ch )){
				int dmg = scale( Random.NormalIntRange( 60, 85 ) );
				if (water) dmg /= 2;
				ch.damage( dmg, new DragonFire() );
				if (ch.isAlive() && !water && !ch.isImmune( Burning.class )) Buff.affect( ch, Burning.class ).reignite( ch, 6f );
				afterHit( ch, "breath_kill" );
			}
			if (!water && !Dungeon.level.pit[c] && Random.Int( 6 ) == 0){
				GameScene.add( Blob.seed( c, fireAmt, DragonFlame.class ) );
			}
		}
	}

	private void endSweep(){
		if (sprite instanceof RedDragonSprite) ((RedDragonSprite) sprite).sweepEnd();
		if (Dungeon.level instanceof DragonBossLevel){
			DragonBossLevel lv = (DragonBossLevel) Dungeon.level;
			for (int p : bPillars) lv.crackPillar( p, stronger() );
		}
		bCells = new int[0];
		bWhen = new int[0];
		bPillars = new int[0];
		bSlice = 0;
		bLeft--;
		if (bLeft > 0){
			bStage = 2;
		} else {
			bStage = 0;
			grounded = false;
			enterPhase( breathsDone + 1 );
		}
	}

	private void enterPhase( int p ){
		phase = Math.min( 4, p );
		switch (phase){
			case 2:
				GLog.w( Messages.get( this, "phase2" ) );
				aimFlood( stronger() ? 12 : 9 );
				break;
			case 3:
				GLog.w( Messages.get( this, "phase3" ) );
				yell( Messages.get( this, "corrupt" ) );
				if (sprite != null && sprite.visible) sprite.emitter().burst( com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle.UP, 20 );
				break;
			case 4:
				GLog.w( Messages.get( this, "phase4" ) );
				yell( Messages.get( this, "enrage" ) );
				aimFlood( stronger() ? 12 : 9 );
				break;
		}
	}

	// ───── 쓰러짐 ─────

	@Override
	public void die( Object cause ) {
		//쓰러진 자리에 옌더의 아뮬렛이 생김 (무엇보다 먼저)
		int where = pos;
		for (Part p : parts()) p.vanish();

		GameScene.bossSlain();
		if (stronger()){
			Badges.validateBossChallengeCompleted();
		} else {
			Statistics.qualifiedForBossChallengeBadge = false;
		}
		if (Statistics.bossScores.length > 4) Statistics.bossScores[4] += 5000;

		super.die( cause );

		if (Dungeon.level instanceof DragonBossLevel){
			((DragonBossLevel) Dungeon.level).onBossDefeated( where );
		}
		DimensionChapter.spawnAmulet( Dungeon.level, where );
		dropHorn( where );
		yell( Messages.get( this, "defeated" ) );
		DimensionChapter.ensureAmulet();
	}

	//합성 재료 '용의 뿔' 하나를 아뮬렛 곁의 빈칸에 떨어뜨림
	private static void dropHorn( int where ){
		int cell = where;
		for (int i : PathFinder.NEIGHBOURS8){
			int c = where + i;
			if (Dungeon.level.insideMap( c ) && Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Dungeon.level.heaps.get( c ) == null){
				cell = c;
				break;
			}
		}
		Dungeon.level.drop( new com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn(), cell ).sprite.drop( where );
	}

	@Override
	public void destroy() {
		super.destroy();
		for (Part p : parts()) p.vanish();
	}

	// ───── 면역 ─────

	//12-20 밤: 해로운 상태를 받되 30%만 (resist). 아군 만들기·타락만 면역, 불길은 제 불 속에 서 있는 불의 용이라 면역(FIERY)
	{
		immunities.add( AllyBuff.class );
		immunities.add( Corruption.class );
		immunities.add( Burning.class );
		//12-20 밤 2: 마비는 면역 (빙결도 몸이 굳는 효과라 함께 면역, 냉기(느려짐)는 받음)
		immunities.add( Paralysis.class );
		immunities.add( Frost.class );
	}

	private static int[] toArray( ArrayList<Integer> l ){
		int[] a = new int[l.size()];
		for (int i = 0; i < a.length; i++) a[i] = l.get( i );
		return a;
	}

	private static ArrayList<Integer> toList( int[] a ){
		ArrayList<Integer> l = new ArrayList<>();
		if (a != null) for (int v : a) l.add( v );
		return l;
	}

	// ───── 저장 ─────

	private static final String FACING = "facing";
	private static final String AWAKE = "awake";
	private static final String BREATHS = "breaths";
	private static final String WANT = "want_breath";
	private static final String PHASE = "phase";
	private static final String PEND = "pend";
	private static final String PEND_CELLS = "pend_cells";
	private static final String PEND_STEP = "pend_step";
	private static final String PEND_DIR = "pend_dir";
	private static final String PEND_FIRE = "pend_fire";
	private static final String FIRE_CD = "fire_cd";
	private static final String RECOVER = "recover";
	private static final String BACK = "back";
	private static final String B_STAGE = "b_stage";
	private static final String B_TURNS = "b_turns";
	private static final String B_LEFT = "b_left";
	private static final String B_CELLS = "b_cells";
	private static final String B_PILLARS = "b_pillars";
	private static final String WARNED = "warned";
	private static final String PART_DMG = "part_dmg";
	private static final String BROKEN = "broken";
	private static final String PEND_WAIT = "pend_wait";
	private static final String SLAM_CD = "slam_cd";
	private static final String GROUNDED = "grounded";
	private static final String SLAM_WARNED = "slam_warned";
	private static final String B_WHEN = "b_when";
	private static final String B_K = "b_k";
	private static final String B_DIR = "b_dir";
	private static final String B_SLICE = "b_slice";
	private static final String COMBO = "combo";
	private static final String RESTING = "resting";
	private static final String REST_WARNED = "rest_warned";
	private static final String ENGAGED = "engaged";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( FACING, facing );
		bundle.put( AWAKE, awake );
		bundle.put( BREATHS, breathsDone );
		bundle.put( WANT, wantBreath );
		bundle.put( PHASE, phase );
		bundle.put( PEND, pend );
		bundle.put( PEND_CELLS, pendCells );
		bundle.put( PEND_STEP, pendStep );
		bundle.put( PEND_DIR, pendDir );
		bundle.put( PEND_FIRE, pendFire );
		bundle.put( FIRE_CD, fireCD );
		bundle.put( RECOVER, recover );
		bundle.put( BACK, backCount );
		bundle.put( B_STAGE, bStage );
		bundle.put( B_TURNS, bTurns );
		bundle.put( B_LEFT, bLeft );
		bundle.put( B_CELLS, bCells );
		bundle.put( B_PILLARS, bPillars );
		bundle.put( WARNED, breathWarned );
		bundle.put( PART_DMG, partDmg );
		bundle.put( BROKEN, broken );
		bundle.put( PEND_WAIT, pendWait );
		bundle.put( SLAM_CD, slamCD );
		bundle.put( GROUNDED, grounded );
		bundle.put( SLAM_WARNED, slamWarned );
		bundle.put( B_WHEN, bWhen );
		bundle.put( B_K, bK );
		bundle.put( B_DIR, bDir );
		bundle.put( B_SLICE, bSlice );
		bundle.put( COMBO, combo );
		bundle.put( RESTING, resting );
		bundle.put( REST_WARNED, restWarned );
		bundle.put( ENGAGED, engaged );
		bundle.put( "dive_cd", diveCD );
		bundle.put( "diving", diving );
		bundle.put( "dive_warned", diveWarned );
		bundle.put( "claw_count", clawCount );
		bundle.put( "flame_claw_warned", flameClawWarned );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		facing = bundle.getInt( FACING );
		if (facing == 0) facing = 1;
		awake = bundle.getBoolean( AWAKE );
		breathsDone = bundle.getInt( BREATHS );
		wantBreath = bundle.getBoolean( WANT );
		phase = Math.max( 1, bundle.getInt( PHASE ) );
		pend = bundle.getInt( PEND );
		pendCells = bundle.getIntArray( PEND_CELLS );
		pendStep = bundle.getInt( PEND_STEP );
		pendDir = bundle.getInt( PEND_DIR );
		pendFire = bundle.getIntArray( PEND_FIRE );
		fireCD = bundle.getInt( FIRE_CD );
		recover = bundle.getInt( RECOVER );
		backCount = bundle.getInt( BACK );
		bStage = bundle.getInt( B_STAGE );
		bTurns = bundle.getInt( B_TURNS );
		bLeft = bundle.getInt( B_LEFT );
		bCells = bundle.getIntArray( B_CELLS );
		bPillars = bundle.getIntArray( B_PILLARS );
		breathWarned = warnedOnce = bundle.getBoolean( WARNED );
		if (pendCells == null) pendCells = new int[0];
		if (pendFire == null) pendFire = new int[0];
		if (bCells == null) bCells = new int[0];
		if (bPillars == null) bPillars = new int[0];
		if (bundle.contains( PART_DMG )){
			int[] pd = bundle.getIntArray( PART_DMG );
			boolean[] br = bundle.getBooleanArray( BROKEN );
			if (pd != null && pd.length == 4) partDmg = pd;
			if (br != null && br.length == 4) broken = br;
		}
		pendWait = bundle.getInt( PEND_WAIT );
		if (bundle.contains( SLAM_CD )) slamCD = bundle.getInt( SLAM_CD );
		grounded = bundle.getBoolean( GROUNDED );
		slamWarned = bundle.getBoolean( SLAM_WARNED );
		bWhen = bundle.getIntArray( B_WHEN );
		//예전 저장(한 번에 뿜는 브레스): 모두 첫 갈래로
		if (bWhen == null || bWhen.length != bCells.length) bWhen = new int[bCells.length];
		bK = bundle.contains( B_K ) ? Math.max( 1, bundle.getInt( B_K ) ) : 1;
		bDir = bundle.contains( B_DIR ) ? bundle.getInt( B_DIR ) : 1;
		if (bDir == 0) bDir = 1;
		bSlice = bundle.getInt( B_SLICE );
		combo = bundle.getInt( COMBO );
		resting = bundle.getBoolean( RESTING );
		restWarned = bundle.getBoolean( REST_WARNED );
		engaged = bundle.getBoolean( ENGAGED );
		if (bundle.contains( "dive_cd" )) diveCD = bundle.getInt( "dive_cd" );
		diving = bundle.getBoolean( "diving" );
		diveWarned = bundle.getBoolean( "dive_warned" );
		clawCount = bundle.getInt( "claw_count" );
		flameClawWarned = bundle.getBoolean( "flame_claw_warned" );
		if (diving && pend != P_DIVE) diving = false;
		if (awake){
			BossHealthBar.assignBoss( this );
			if (HP <= HT / 2) BossHealthBar.bleed( true );
		}
	}

	// ───── 부위 칸 ─────

	//고룡 몸의 둘레 칸. 그림은 본체가 그리고, 이 칸은 맞는 자리만 맡음
	public static class Part extends Mob {

		{
			spriteClass = RedDragonSprite.Part.class;

			HP = HT = 1000;
			defenseSkill = 30;
			EXP = 0;
			maxLvl = -2;
			lootChance = 0;

			flying = true;
			state = PASSIVE;

			properties.add( Property.BOSS );
			properties.add( Property.LARGE );
			properties.add( Property.FIERY );
			properties.add( Property.IMMOVABLE );
			//면역·저항은 본체를 따름 (isImmune·resist)
		}

		public int ox, oy;
		private RedDragon core;
		private boolean gone = false;

		public RedDragon core(){
			if (Dungeon.level == null) return null;
			if (core == null || !core.isAlive() || !Dungeon.level.mobs.contains( core )){
				core = RedDragon.find();
			}
			return core;
		}

		@Override
		protected boolean act() {
			RedDragon c = core();
			if (c == null){
				vanish();
				return true;
			}
			alignment = c.alignment;
			HT = c.HT; HP = c.HP;
			//깨어 있는 동안은 싸우는 상태로 (원작 동료·거울상은 가만히 있는(PASSIVE) 몹을 노리지 않음)
			state = c.awake() ? HUNTING : PASSIVE;
			//본체로 옮긴 마비·빙결이 부위 칸에도 남긴 표시는 지움 (attachTo 가 넘겨받은 칸에도 셈을 올림)
			paralysed = 0;
			//부위에 걸린 해로운 상태는 본체로 옮김 (예전 저장 등)
			for (Buff b : buffs()){
				if (b.type == Buff.buffType.NEGATIVE) moveToCore( b, c );
			}
			spend( TICK );
			return true;
		}

		//부위 칸에 거는 해로운 상태는 본체에 걸림: 같은 종류가 이미 있으면 그것을 돌려줘서(Buff.affect·prolong) 늘어나게
		@Override
		public synchronized <T extends Buff> T buff( Class<T> c ) {
			RedDragon core = core();
			if (core != null){
				T b = core.buff( c );
				if (b != null && b.type == Buff.buffType.NEGATIVE) return b;
			}
			return super.buff( c );
		}

		@Override
		public synchronized boolean add( Buff buff ) {
			RedDragon c = core();
			if (c != null && !gone && buff.type == Buff.buffType.NEGATIVE){
				//본체에 붙임 (붙인 버프의 target 은 본체가 됨, 뒤이은 spend 도 본체의 것에)
				return buff.attachTo( c );
			}
			return super.add( buff );
		}

		private void moveToCore( Buff b, RedDragon c ){
			com.watabou.utils.Bundle bd = new com.watabou.utils.Bundle();
			b.storeInBundle( bd );
			Class<? extends Buff> cls = b.getClass();
			b.detach();
			if (c.buff( cls ) != null) return;
			Buff nb = Reflection.newInstance( cls );
			if (nb != null && nb.attachTo( c )) nb.restoreFromBundle( bd );
		}

		@Override
		public boolean isImmune( Class effect ) {
			RedDragon c = core();
			return c != null ? c.isImmune( effect ) : super.isImmune( effect );
		}

		@Override
		public float resist( Class effect ) {
			RedDragon c = core();
			return c != null ? c.resist( effect ) : super.resist( effect );
		}

		@Override
		public String name() {
			RedDragon c = core();
			return c != null ? c.name() : super.name();
		}

		@Override
		public String description() {
			RedDragon c = core();
			return c != null ? c.description() : super.description();
		}

		@Override
		public void damage( int dmg, Object src ) {
			RedDragon c = core();
			if (c == null || gone) return;
			c.damageFromPart( this, dmg, src );
			if (c.isAlive()) HP = c.HP;
		}

		@Override
		public boolean isInvulnerable( Class effect ) {
			RedDragon c = core();
			return c != null ? c.bodyInvulnerable( effect ) : super.isInvulnerable( effect );
		}

		@Override
		public int defenseSkill( Char enemy ) {
			RedDragon c = core();
			return c != null ? c.defenseSkill( enemy ) : super.defenseSkill( enemy );
		}

		@Override
		public int drRoll() {
			RedDragon c = core();
			return c != null ? c.drRoll() : super.drRoll();
		}

		@Override
		public boolean surprisedBy( Char enemy, boolean attacking ) {
			RedDragon c = core();
			return c != null ? c.surprisedBy( enemy, attacking ) : super.surprisedBy( enemy, attacking );
		}

		@Override
		protected boolean getCloser( int target ) {
			return false;
		}

		@Override
		protected boolean getFurther( int target ) {
			return false;
		}

		//따로 쓰러지지 않음 (본체가 쓰러질 때 함께 사라짐)
		@Override
		public void die( Object cause ) {
			RedDragon c = core();
			if (c != null && !gone){
				HP = c.HP;
				return;
			}
			vanish();
		}

		void vanish(){
			if (gone) return;
			gone = true;
			HP = 0;
			alignment = Alignment.NEUTRAL;
			destroy();
			if (sprite != null) sprite.killAndErase();
		}

		private static final String OX = "ox", OY = "oy";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( OX, ox );
			bundle.put( OY, oy );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			ox = bundle.getInt( OX );
			oy = bundle.getInt( OY );
		}
	}

	// ───── 요그의 타락 (3단계부터 맞으면 회복이 멈춤) ─────

	public static class Blight extends FlavourBuff {

		public static final float DURATION = 8f;

		{
			type = buffType.NEGATIVE;
			announced = true;
		}

		@Override
		public int icon() {
			return BuffIndicator.CORRUPT;
		}

		@Override
		public void tintIcon( com.watabou.noosa.Image icon ) {
			icon.hardlight( 0.7f, 0.3f, 1f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (DURATION - visualcooldown()) / DURATION );
		}
	}
}
