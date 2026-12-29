/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도전 '뒤집힌 던전': 던전 최하층(25층)에서 시작해 1층 지상 계단으로 탈출 (12-24, 사용자 기획)
 *  - Dungeon.depth 는 그대로 '진행도' 1→25 로 씀 (아이템 수급·상자·함정 피해·화상 등 성장 곡선이 원작 그대로)
 *  - 화면에 보이는 층은 floor() = 26 - 진행도
 *  - 지형·몹·퀘스트는 eq() = 그 지역에서 같은 차례인 원작 층
 *      진행도  1    → 텅 빈 25층 보스방 (InvertedStartLevel: 내려가는 계단은 막혀 있고 몹·물건 없음)
 *      진행도  2~5  → 지옥 21~24층            (24~21층, 층마다 악마 소환수 하나)
 *      진행도  6    → 20층 드워프 왕,   7~10 → 도시 16~19   (19~16층)
 *      진행도 11    → 15층 광산 보스,  12~15 → 광산 11~14   (14~11층)
 *      진행도 16    → 10층 텐구,       17~20 → 감옥 6~9     ( 9~ 6층)
 *      진행도 21    →  5층 구,         22~25 → 하수도 1~4   ( 4~ 1층)
 *  - 몹: 원작 능력치 곡선에서 (지금 진행도 값 / 그 몹이 원래 나오던 층 값) 만큼 곱함 → 지옥 몹은 쥐만큼 약하고 쥐는 지옥 몹만큼 강함
 *  - 보스 층(Level.reversed): 원래 출구 쪽에서 들어와 원래 입구로 올라감. 올라가는 계단은 보스를 쓰러뜨려야 드러남
 *  - 상점은 원작과 같은 층: 20층 왕의 방 뒤뜰(수수께끼의 무언가), 16층(임프 퀘스트를 마쳤으면 임프), 11층, 6층
 *  - 보스: 처음 만나는 드워프 왕이 구의 능력치, 마지막 구가 드워프 왕의 능력치 (bossRow)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AscensionChallenge;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.Ratmogrify;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Imp;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultBossElemental;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.KingsCrown;
import com.shatteredpixel.shatteredpixeldungeon.items.TengusMask;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.levels.VaultLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelStreetLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.SurfaceScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage;
import com.watabou.noosa.Game;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

public class InvertedDungeon {

	public static final int FLOORS = 25;

	public static boolean on(){
		return on( Dungeon.challenges );
	}

	public static boolean on( int challenges ){
		return (challenges & Challenges.INVERTED_DUNGEON) != 0;
	}

	// ───── 층 번호 ─────

	//화면에 보이는 층
	public static int floor(){
		return floor( Dungeon.depth );
	}

	public static int floor( int depth ){
		return floor( depth, Dungeon.challenges );
	}

	public static int floor( int depth, int challenges ){
		return on( challenges ) && depth >= 1 && depth <= FLOORS ? FLOORS + 1 - depth : depth;
	}

	//지형·몹이 따르는 원작 층
	public static int eq(){
		return eq( Dungeon.depth );
	}

	public static int eq( int depth ){
		return eq( depth, Dungeon.challenges );
	}

	private static final int[] EQ = { 0,
			25, 21, 22, 23, 24,
			20, 16, 17, 18, 19,
			15, 11, 12, 13, 14,
			10, 6, 7, 8, 9,
			5, 1, 2, 3, 4 };

	public static int eq( int depth, int challenges ){
		return on( challenges ) && depth >= 1 && depth <= FLOORS ? EQ[depth] : depth;
	}

	//시작 층: 요그제바가 떠난 텅 빈 보스방
	public static boolean emptyStart(){
		return on() && Dungeon.branch == 0 && Dungeon.depth == 1;
	}

	//처음 싸우는 층 (24층). 비어 있는 시작 층 몫의 몹·물건을 여기에 얹음
	public static boolean firstFight(){
		return on() && Dungeon.branch == 0 && Dungeon.depth == 2;
	}

	public static boolean bossLevel( int depth ){
		return depth == 6 || depth == 11 || depth == 16 || depth == 21;
	}

	//상점 방이 있는 층: 화면 16·11·6층 (원작과 같은 층). 첫 상점은 화면 20층 드워프 왕의 방 안 (CityBossLevel)
	public static boolean shopLevel( int depth ){
		return depth == IMP_SHOP || depth == 15 || depth == 20;
	}

	//드워프 도시 끝자락 (화면 16층)
	private static final int IMP_SHOP = 10;

	//상점 물건을 고르는 원작 층 (네 상점이 차례대로 원작 6·11·16·20층)
	public static int shopDepth(){
		if (!on() || Dungeon.branch != 0) return Dungeon.depth;
		if (Dungeon.depth <= 6) return 6;
		if (Dungeon.depth <= IMP_SHOP) return 11;
		return Dungeon.depth <= 15 ? 16 : 20;
	}

	//임프 퀘스트를 마쳤으면 도시 끝자락의 상인 자리에 임프가 나옴
	public static boolean impShop(){
		return on() && Dungeon.branch == 0 && Dungeon.depth == IMP_SHOP && Imp.Quest.isCompleted();
	}

	//임프의 상점에만 있는 마법 막대 하나 (+1 이상)
	public static Wand impWand(){
		Wand w = (Wand) Generator.random( Generator.Category.WAND );
		w.cursed = false;
		w.identify( false ).level( 1 + Random.chances( new float[]{ 70, 25, 5 } ) );
		w.curCharges = w.maxCharges;
		return w;
	}

	//떨어지면 도착하는 층: 이미 지나온 아래층
	public static int fallDepth(){
		return on() ? Math.max( 1, Dungeon.depth - 1 ) : Dungeon.depth + 1;
	}

	//낭떠러지로 떨어뜨린 물건이 나타나는 층 (맨 아래층에서는 다음에 오를 층)
	public static int dropDepth(){
		if (!on()) return Dungeon.depth + 1;
		return Dungeon.depth <= 1 ? 2 : Dungeon.depth - 1;
	}

	// ───── 능력치 곡선 ─────

	public static final int HP = 0, DMG = 1, ACC = 2, EVA = 3, DR = 4, XP = 5;

	//원작 몹들의 층별 평균 (1·3·5…25층, 사이는 이어 씀)
	private static final float[][] CURVE = {
			{ 9, 15, 21, 30, 38, 42, 50, 58, 66, 80, 90, 100, 110 },               //체력
			{ 2.5f, 4, 5, 7, 8.5f, 12, 15, 17, 18.5f, 22, 26, 30, 33 },            //공격력
			{ 8, 11, 12, 13, 15, 17, 20, 22, 26, 29, 33, 36, 38 },                 //명중
			{ 3, 5, 6, 10, 12, 15, 15.5f, 17, 19, 21, 23, 24, 25 },                //회피
			{ 1, 2.5f, 3, 5, 5.5f, 6, 7, 8, 8.5f, 9.5f, 10.5f, 12, 13 },           //방어 (최대)
			{ 1.4f, 3, 4, 6, 7, 7.5f, 8.5f, 9.5f, 11, 11.5f, 12.5f, 13.5f, 14 },   //경험치
	};

	static float curve( int stat, float depth ){
		float[] c = CURVE[stat];
		float x = (Math.max( 1, Math.min( FLOORS, depth ) ) - 1) / 2f;
		int i = Math.min( c.length - 2, (int) x );
		return c[i] + (c[i + 1] - c[i]) * (x - i);
	}

	//몹이 원래 나오던 층 (좁은 종류를 앞에 둠)
	private static final Object[][] NATIVE = {
			{ Elemental.NewbornFireElemental.class, 8f }, { RotHeart.class, 8f }, { RotLasher.class, 8f },
			{ FetidRat.class, 2.5f }, { GnollTrickster.class, 3f }, { GreatCrab.class, 4f },
			{ Rat.class, 1f }, { Snake.class, 1.5f }, { Gnoll.class, 2f }, { Swarm.class, 3f }, { Crab.class, 3f }, { Slime.class, 4f },
			{ Skeleton.class, 6f }, { Thief.class, 7f }, { DM100.class, 7f }, { Guard.class, 8f }, { Necromancer.class, 8f },
			{ Bat.class, 11f }, { Brute.class, 11.5f }, { Shaman.class, 12f }, { Spinner.class, 12f }, { DM200.class, 13f },
			{ Ghoul.class, 16f }, { Elemental.class, 16f }, { Warlock.class, 17f }, { Monk.class, 17f }, { Golem.class, 18f },
			{ Succubus.class, 21f }, { Eye.class, 22f }, { RipperDemon.class, 22f }, { DemonSpawner.class, 22f }, { Scorpio.class, 23f },
	};

	//지옥 네 층(진행도 2~5)의 몹: 첫 층이 비어 경험치·장비가 한 층 늦으므로 원작 1~4층 끝에 맞춰 한 걸음 약하게
	private static float point( int p ){
		return Dungeon.branch == 0 && p >= 2 && p <= 5 ? 1 + (p - 2) * 1.25f : p;
	}

	//초반(화면 24~16층)의 지옥·드워프 몹. 능력치만이 아니라 특수 능력도 그 구간에 맞게 약함 (각 몹 코드에서 물어봄)
	public static boolean mild( Char ch ){
		return on() && Dungeon.branch == 0 && Dungeon.depth <= 10 && nativeDepth( ch ) >= 16 && factor( ch, DMG ) > 0;
	}

	private static float nativeDepth( Char ch ){
		for (Object[] row : NATIVE){
			if (((Class<?>) row[0]).isInstance( ch )) return (Float) row[1];
		}
		return -1;
	}

	private static boolean strong(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	//보스: { 최대 체력, 공격력 배율, 명중 배율, 회피 배율, 방어 배율, 경험치 }
	private static float[] bossRow( Char ch ){
		//20층: 드워프 왕 = 구의 능력치
		if (ch instanceof DwarfKing)    return new float[]{ strong() ? 144 : 120, 0.3f, 0.5f, 0.4f, 0.25f, 10 };
		//15층: 광산 보스 = 텐구의 능력치
		if (ch instanceof DM300 || ch instanceof CrystalCore || ch instanceof GnollWarlord || ch instanceof VampireLord)
										return new float[]{ strong() ? 250 : 200, 0.5f, 1f, 1f, 0.5f, 20 };
		if (ch instanceof Pylon)        return new float[]{ strong() ? 55 : 35, 0.5f, 1f, 1f, 1f, 0 };
		//10층: 텐구 = DM-300의 능력치
		if (ch instanceof Tengu)        return new float[]{ strong() ? 400 : 300, 2.1f, 1.15f, 1f, 2f, 30 };
		//5층: 구 = 드워프 왕의 능력치 (왕이 옥좌에서 두르는 보호막 몫까지 체력으로. 공격력은 Goo.damageRoll)
		if (ch instanceof Goo)          return new float[]{ strong() ? 700 : 550, 1f, 2.8f, 2.5f, 4f, 40 };
		return null;
	}

	//이 도전에서 능력치를 바꾸는 몹인지. 동료·소환수·NPC·층수로 능력치가 정해지는 몹(석상·미믹 등)은 뺌
	private static float factor( Char ch, int stat ){
		if (!on() || !(ch instanceof Mob) || ch instanceof NPC || ch instanceof SummonMob) return -1;
		if (ch instanceof Ratmogrify.TransmogRat) ch = ((Ratmogrify.TransmogRat) ch).getOriginal();
		if (ch == null) return -1;
		//악마 계약서로 부른 악마: 영웅 레벨에 비례 (체력은 계약이 스스로 맞춤)
		com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DemonContract.Pact pact = ch.buff( com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DemonContract.Pact.class );
		if (pact != null) return stat == HP || stat == XP ? -1 : pact.factor( stat );
		if (ch.buff( TamerPartner.Bond.class ) != null
				|| ch.buff( AscensionChallenge.AscensionBuffBlocker.class ) != null) return -1;
		if (ch instanceof TamedFireElemental || (ch instanceof Elemental && ((Elemental) ch).isSummonedAlly())) return -1;

		float[] boss = bossRow( ch );
		if (boss != null){
			if (stat == HP) return boss[0] / Math.max( 1, ch.HT );
			if (stat == XP) return boss[5] / Math.max( 1, ((Mob) ch).EXP );
			return boss[stat];
		}

		int p = Dungeon.depth;
		//임프의 금고: 가진 장비와 상관없이 짜인 곳이라 영웅 레벨만큼만 낮춤
		if (Dungeon.level instanceof VaultLevel){
			if (ch instanceof VaultBossElemental && stat == HP) return 1;
			return curve( stat, p ) / curve( stat, 17 );
		}

		float n = nativeDepth( ch );
		if (n < 0){
			//광산 보스가 부르는 부하·장치
			if (p == 11 && Dungeon.branch == 0 && ch.alignment == Char.Alignment.ENEMY){
				if (stat == HP) return ch.HT > 10 ? 0.67f : 1;
				if (stat == DMG || stat == DR) return 0.5f;
			}
			return -1;
		}
		float r = curve( stat, point( p ) ) / curve( stat, n );
		if (p == 6 && Dungeon.branch == 0){
			//드워프 왕이 부르는 하수인은 더 약하게 (첫 보스라 여럿을 한꺼번에 상대하기 어려움)
			if (stat == HP) r *= 0.6f;
			if (stat == DMG) r *= 0.7f;
		}
		//원래 체력이 유난히 많은 몹(파리 떼)이 보스만 해지지 않도록 (강해지는 쪽만)
		if (stat == HP && r > 1){
			r = Math.max( 1, Math.min( r, curve( HP, p ) * 1.6f / ch.HT ) );
		}
		//원래 회피가 유난히 높은 몹(뱀)이 아예 안 맞게 되지 않도록
		if (stat == EVA && ((Mob) ch).defenseSkill > 0){
			r = Math.min( r, curve( EVA, p ) * 1.6f / ((Mob) ch).defenseSkill );
		}
		return r;
	}

	//배율이 없으면 -1 (AscensionChallenge.statModifier 가 봄: 피해)
	public static float dmgModifier( Char ch ){
		return factor( ch, DMG );
	}

	//명중·회피·방어: 도전이 꺼져 있으면 원래 배율 그대로
	public static float modifier( Char ch, int stat ){
		if (!on()) return AscensionChallenge.statModifier( ch );
		float f = factor( ch, stat );
		return f < 0 ? 1 : f;
	}

	//보스·장치가 직접 주는 피해 (공격 판정을 거치지 않는 것)
	public static int bossDmg( int dmg ){
		if (!on() || dmg <= 0) return dmg;
		float f = 1;
		if (Dungeon.level instanceof VaultLevel) f = curve( DMG, Dungeon.depth ) / curve( DMG, 17 );
		else if (Dungeon.branch != 0) return dmg;
		else if (Dungeon.depth == 6) f = 0.3f;
		else if (Dungeon.depth == 11) f = 0.5f;
		return Math.max( 1, Math.round( dmg * f ) );
	}

	//후반: 감옥·하수도 (화면 9~1층) — 몬스터가 특수 능력을 하나씩 지님 (InvertedGift)
	public static boolean lateGame(){
		return on() && Dungeon.branch == 0 && Dungeon.depth >= 16 && Dungeon.depth <= FLOORS;
	}

	//두 번째 보스(광산)의 기술 간격: 텐구 자리에 맞게 40% 느리게
	public static int pace( int cooldown ){
		return on() && Dungeon.depth == 11 ? (int) Math.ceil( cooldown * 1.4f ) : cooldown;
	}

	//몹이 층에 놓일 때 (Mob.onAdd): 체력·최대 레벨은 한 번만(저장됨), 경험치는 저장되지 않아 불러올 때마다
	public static void onAdd( Mob m ){
		//쥐로 변한 몹은 이미 맞춰진 능력치를 그대로 물려받음
		if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.Ratmogrify.TransmogRat) return;
		if (!m.invertedXp){
			m.invertedXp = true;
			float f = factor( m, XP );
			if (f > 0 && m.EXP > 0) m.EXP = Math.max( 1, Math.round( m.EXP * f ) );
		}
		if (!m.invertedScaled){
			float f = factor( m, HP );
			if (f > 0){
				m.invertedScaled = true;
				float percent = m.HP / (float) Math.max( 1, m.HT );
				m.HT = Math.max( 1, Math.round( m.HT * f ) );
				m.HP = m.HP <= 0 ? m.HP : Math.max( 1, Math.round( m.HT * percent ) );
				if (nativeDepth( m ) > 0 && m.maxLvl > 0) m.maxLvl = Dungeon.depth + 4;
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedGift.grant( m );
			}
		}
	}

	// ───── 보스 보상: 차례에 맞춤 (두 번째 보스 = 전직 가면, 마지막 보스 = 왕관) ─────

	public static void bossReward( Mob boss ){
		if (!on()) return;
		int cell = boss.pos;
		if (Dungeon.depth == 11 && Dungeon.hero.subClass == HeroSubClass.NONE){
			Dungeon.level.drop( AnotherMode.isMagus( Dungeon.hero ) ? new com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire() : new TengusMask(), cell ).sprite.drop();
		} else if (Dungeon.depth == 21){
			Dungeon.level.drop( new KingsCrown(), cell ).sprite.drop();
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.onCrown();
		}
	}

	//배지: 몇 번째 보스인지 (원작 5·10·15·20층)
	public static int badgeDepth(){
		return on() && bossLevel( Dungeon.depth ) ? Dungeon.depth - 1 : Dungeon.depth;
	}

	// ───── 계단 ─────

	//보스를 쓰러뜨려 올라가는 길이 열렸을 때
	public static void upOpened(){
		GLog.p( Messages.get( InvertedDungeon.class, "up_open" ) );
	}

	//예전 저장의 보스 층은 계단을 맞바꾸지 않았으므로, 이름·설명만 실제 방향에 맞춤
	public static int stairTile( int tile ){
		if (Dungeon.level != null && Dungeon.level.reversed) return tile;
		if (!on() || Dungeon.branch != 0 || !bossLevel( Dungeon.depth )) return tile;
		if (tile == Terrain.ENTRANCE) return Terrain.EXIT;
		if (tile == Terrain.EXIT || tile == Terrain.UNLOCKED_EXIT) return Terrain.ENTRANCE;
		return tile;
	}

	//맨 아래 계단과 지상 계단을 가로챔. true 면 여기서 처리함
	public static boolean handleTransition( final Hero hero, LevelTransition t ){
		if (!on()) return false;
		//왕의 광장의 성문: 기사단도, 왕국의 최강자도 막지 못했음 → 결말
		if (Dungeon.level instanceof CitadelSquareLevel && t.type == LevelTransition.Type.REGULAR_EXIT){
			final CitadelSquareLevel square = (CitadelSquareLevel) Dungeon.level;
			Game.runOnRenderThread( new Callback() {
				@Override
				public void call() {
					//그림자를 쓰러뜨린 뒤: 이제 누구를 위해 나가는지는 정해져 있음
					if (square.freed()){
						GameScene.show( new WndOptions( Icons.get( Icons.STAIRS ),
								Messages.get( InvertedDungeon.class, "end_title" ), Messages.get( InvertedDungeon.class, "free_text" ),
								Messages.get( InvertedDungeon.class, "free_go" ), Messages.get( InvertedDungeon.class, "end_wait" ) ){
							@Override
							protected void onSelect( int index ){
								if (index == 0) ending( false );
							}
						} );
						return;
					}
					GameScene.show( new WndOptions( Icons.get( Icons.STAIRS ),
							Messages.get( InvertedDungeon.class, "end_title" ), Messages.get( InvertedDungeon.class, "end_text" ),
							Messages.get( InvertedDungeon.class, "end_his" ), Messages.get( InvertedDungeon.class, "end_mine" ),
							Messages.get( InvertedDungeon.class, "end_wait" ) ){
						@Override
						protected void onSelect( int index ){
							if (index == 0) ending( true );
							else if (index == 1) mine( square );
						}
					} );
				}
			} );
			return true;
		}
		if (Dungeon.branch != 0) return false;
		if (Dungeon.depth == 1 && t.type == LevelTransition.Type.REGULAR_ENTRANCE){
			Game.runOnRenderThread( new Callback() {
				@Override
				public void call() {
					GameScene.show( new WndTitledMessage( Icons.get( Icons.STAIRS ),
							Messages.get( InvertedDungeon.class, "abyss_title" ), Messages.get( InvertedDungeon.class, "abyss" ) ) );
				}
			} );
			return true;
		}
		//1층의 계단: 지상, 던전 위에 선 왕도로 (12-26, 사용자 요청)
		if (Dungeon.depth == FLOORS && t.type == LevelTransition.Type.REGULAR_EXIT){
			final int stairs = t.cell();
			if (Dungeon.levelHasBeenGenerated( FLOORS, CitadelStreetLevel.BRANCH )){
				CitadelLevel.enter( stairs );
				return true;
			}
			Game.runOnRenderThread( new Callback() {
				@Override
				public void call() {
					GameScene.show( new WndOptions( Icons.get( Icons.STAIRS ),
							Messages.get( InvertedDungeon.class, "out_title" ), Messages.get( InvertedDungeon.class, "out_text" ),
							Messages.get( InvertedDungeon.class, "out_go" ), Messages.get( InvertedDungeon.class, "end_wait" ) ){
						@Override
						protected void onSelect( int index ){
							if (index == 0) CitadelLevel.enter( stairs );
						}
					} );
				}
			} );
			return true;
		}
		return false;
	}

	//'나를 위해': 발밑의 그림자가 떨어져 나와 앞을 막음 (12-26, 사용자 요청). 쓰러뜨려야 결말로 감
	private static void mine( final CitadelSquareLevel square ){
		GameScene.show( new WndTitledMessage( Icons.get( Icons.STAIRS ),
				Messages.get( InvertedDungeon.class, "end_mine" ), Messages.get( InvertedDungeon.class, "shadow_text" ) ){
			private boolean left = false;
			@Override
			public void hide(){
				super.hide();
				if (left) return;
				left = true;
				square.raiseShadow();
			}
		} );
	}

	//두 갈래 결말: 그의 목적을 위해 / 당신을 위해 (둘 다 승리)
	private static void ending( boolean his ){
		CitadelLevel.served = his;
		GameScene.show( new WndTitledMessage( Icons.get( Icons.STAIRS ),
				Messages.get( InvertedDungeon.class, his ? "end_his" : "end_mine" ),
				Messages.get( InvertedDungeon.class, his ? "his_text" : "mine_text" )
						+ (CitadelLevel.slain > 0 ? "\n\n" + Messages.get( InvertedDungeon.class, his ? "his_blood" : "mine_blood" ) : "") + withFriend( his ) ){
			private boolean left = false;
			@Override
			public void hide(){
				super.hide();
				if (left) return;
				left = true;
				Game.switchScene( SurfaceScene.class, new Game.SceneChangeCallback() {
					@Override
					public void beforeCreate(){}
					@Override
					public void afterCreate(){
						Badges.validateVictory();
						Badges.validateChampion( Challenges.activeChallenges() );
						Dungeon.win( InvertedDungeon.class );
						Dungeon.deleteGame( GamesInProgress.curSlot, true );
						Badges.saveGlobal();
					}
				} );
			}
		} );
	}

	//살려 보낸 보스는 결말에도 곁에 있음. 그의 목적을 위해 나갔으면 떠나고 없음 (12-27, 사용자 요청)
	private static String withFriend( boolean his ){
		if (CitadelLevel.friend() == null) return "";
		return "\n\n" + Messages.get( InvertedDungeon.class, his ? "his_friend" : "mine_friend", Messages.get( CitadelLevel.friend(), "name" ) );
	}

	//지역에 처음 들어설 때의 글 (region: 원작 지역 1~5)
	public static String story( int region ){
		return Messages.get( InvertedDungeon.class, "story_" + region );
	}
}
