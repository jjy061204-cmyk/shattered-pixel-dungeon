/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.keys.WornKey;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.GooBlob;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.GooSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;
import com.watabou.utils.GameMath;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

public class Goo extends Mob {

	{
		HP = HT = Dungeon.isChallenged(Challenges.STRONGER_BOSSES) ? 120 : 100;
		EXP = 10;
		defenseSkill = 8;
		spriteClass = GooSprite.class;

		properties.add(Property.BOSS);
		properties.add(Property.DEMONIC);
		properties.add(Property.ACIDIC);
	}

	private int pumpedUp = 0;
	private int healInc = 1;

	@Override
	public int damageRoll() {
		int min = 1;
		int max = (HP*2 <= HT) ? 12 : 8;
		int pump = 3;
		//모드: 뒤집힌 던전의 마지막 보스 (드워프 왕의 공격력)
		if (com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.on()){
			min = (HP*2 <= HT) ? 20 : 16;
			max = (HP*2 <= HT) ? 32 : 28;
			pump = 2;
		}
		if (pumpedUp > 0) {
			pumpedUp = 0;
			if (enemy == Dungeon.hero) {
				Statistics.qualifiedForBossChallengeBadge = false;
				Statistics.bossScores[0] -= 100;
			}
			return Random.NormalIntRange( min*pump, max*pump );
		} else {
			return Random.NormalIntRange( min, max );
		}
	}

	@Override
	public int attackSkill( Char target ) {
		int attack = 10;
		if (HP*2 <= HT) attack = 15;
		if (pumpedUp > 0) attack *= 2;
		return attack;
	}

	@Override
	public int defenseSkill(Char enemy) {
		return (int)(super.defenseSkill(enemy) * ((HP*2 <= HT)? 1.5 : 1));
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange(0, 2);
	}

	@Override
	public boolean act() {

		if (state != HUNTING && pumpedUp > 0){
			pumpedUp = 0;
			sprite.idle();
		}

		if (!flying && Dungeon.level.water[pos] && HP < HT) {
			int heal = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.on() ? healInc*4 : healInc;
			HP += heal;
			Statistics.qualifiedForBossChallengeBadge = false;

			LockedFloor lock = Dungeon.hero.buff(LockedFloor.class);
			if (lock != null){
				if (Dungeon.isChallenged(Challenges.STRONGER_BOSSES))   lock.removeTime(healInc);
				else                                                    lock.removeTime(healInc*1.5f);
			}

			if (Dungeon.level.heroFOV[pos] ){
				sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString(heal), FloatingText.HEALING );
			}
			if (Dungeon.isChallenged(Challenges.STRONGER_BOSSES) && healInc < 3) {
				healInc++;
			}
			if (HP*2 > HT) {
				BossHealthBar.bleed(false);
				((GooSprite)sprite).spray(false);
				HP = Math.min(HP, HT);
			}
		} else {
			healInc = 1;
		}
		
		if (state != SLEEPING){
			Dungeon.level.seal();
		}

		if (com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.on() && invertedAct()) return true;

		return super.act();
	}

	//───── 모드: 뒤집힌 던전의 마지막 보스 — 왕관을 삼킨 구 ─────
	// 1단계(체력 2/3까지) 점액 포격 · 2단계 갈라짐 + 포격 · 3단계(1/3부터) 왕관 파동 + 포격. 모두 바닥에 예고함

	private int skillCD = 4;
	private int splits = 0;
	private boolean lastWave = false;

	private int invertedPhase(){
		return HP*3 > HT*2 ? 1 : HP*3 > HT ? 2 : 3;
	}

	private boolean invertedAct(){
		Char h = Dungeon.hero;
		if (state != HUNTING || paralysed > 0 || pumpedUp > 0 || !h.isAlive()) return false;
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()) fieldOfView = new boolean[Dungeon.level.length()];
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		boolean strong = Dungeon.isChallenged(Challenges.STRONGER_BOSSES);
		int phase = invertedPhase();

		//단계가 넘어갈 때마다 몸이 갈라져 조각이 솟아남
		if (splits < phase - 1){
			splits++;
			skillCD = 1;   //갈라진 직후 새 단계의 기술을 보여 줌
			java.util.ArrayList<Integer> open = new java.util.ArrayList<>();
			for (int c = 0; c < Dungeon.level.length(); c++){
				int d = Dungeon.level.distance( c, pos );
				if (d >= 2 && d <= 3 && Dungeon.level.passable[c] && fieldOfView[c] && Actor.findChar( c ) == null) open.add( c );
			}
			Random.shuffle( open );
			java.util.HashSet<Integer> cells = new java.util.HashSet<>();
			for (int i = 0; i < open.size() && i < (strong ? 3 : 2); i++) cells.add( open.get( i ) );
			tell( "goo_split" );
			yell( Messages.get( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.class, "goo_split_yell" ) );
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.aim( this, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.Kind.SPAWN, cells, 0, 0, 1f, null );
			spend( TICK );
			return true;
		}

		if (skillCD > 0){
			skillCD--;
			return false;
		}
		if (!fieldOfView[h.pos] || h.invisible > 0 || Dungeon.level.distance( pos, h.pos ) > 8) return false;

		skillCD = 8 - phase - (strong ? 1 : 0);
		java.util.HashSet<Integer> cells = new java.util.HashSet<>();
		if (phase == 3 && !lastWave){
			//왕관 파동: 먼저 십자, 한 박자 뒤에 대각선
			lastWave = true;
			java.util.HashSet<Integer> diagonal = new java.util.HashSet<>();
			for (int n : PathFinder.NEIGHBOURS8){
				boolean straight = Math.abs( n ) == 1 || Math.abs( n ) == Dungeon.level.width();
				int c = pos;
				for (int i = 0; i < 7; i++){
					c += n;
					if (!Dungeon.level.insideMap( c ) || Dungeon.level.solid[c]) break;
					(straight ? cells : diagonal).add( c );
				}
			}
			tell( "goo_wave" );
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.aim( this, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.Kind.WAVE, cells, 16, 26, 0, Goo.class );
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.aim( this, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.Kind.WAVE, diagonal, 16, 26, 1f, Goo.class );
			spend( 2*TICK );
			return true;
		}

		//점액 포격: 영웅 자리와 그 둘레 몇 곳에 십자 모양으로
		lastWave = false;
		plus( h.pos, cells );
		java.util.ArrayList<Integer> near = new java.util.ArrayList<>();
		for (int c = 0; c < Dungeon.level.length(); c++){
			int d = Dungeon.level.distance( c, h.pos );
			if (d >= 2 && d <= 3 && !Dungeon.level.solid[c] && fieldOfView[c]) near.add( c );
		}
		Random.shuffle( near );
		for (int i = 0; i < near.size() && i < 1 + phase; i++) plus( near.get( i ), cells );
		tell( "goo_spit" );
		com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.aim( this, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike.Kind.GOO, cells, 10 + 2*phase, 18 + 2*phase, 0, Goo.class );
		spend( TICK );
		return true;
	}

	private void tell( String key ){
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.WARNING, Messages.get( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.class, key ) );
		com.watabou.noosa.audio.Sample.INSTANCE.play( com.shatteredpixel.shatteredpixeldungeon.Assets.Sounds.CHARGEUP, 1f, 0.8f );
	}

	private static void plus( int center, java.util.HashSet<Integer> cells ){
		cells.add( center );
		for (int n : PathFinder.NEIGHBOURS4){
			int c = center + n;
			if (Dungeon.level.insideMap( c ) && !Dungeon.level.solid[c]) cells.add( c );
		}
	}

	@Override
	protected boolean canAttack( Char enemy ) {
		if (pumpedUp > 0){
			//we check both from and to in this case as projectile logic isn't always symmetrical.
			//this helps trim out BS edge-cases
			return Dungeon.level.distance(enemy.pos, pos) <= 2
						&& new Ballistica( pos, enemy.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID).collisionPos == enemy.pos
						&& new Ballistica( enemy.pos, pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID).collisionPos == pos;
		} else {
			return super.canAttack(enemy);
		}
	}

	@Override
	public int attackProc( Char enemy, int damage ) {
		damage = super.attackProc( enemy, damage );
		if (Random.Int( 3 ) == 0) {
			Buff.affect( enemy, Ooze.class ).set( Ooze.DURATION );
			enemy.sprite.burst( 0x000000, 5 );
		}

		if (pumpedUp > 0) {
			PixelScene.shake( 3, 0.2f );
		}

		return damage;
	}

	@Override
	public void updateSpriteState() {
		super.updateSpriteState();

		if (pumpedUp > 0){
			((GooSprite)sprite).pumpUp( pumpedUp );
		}
	}

	@Override
	protected boolean doAttack( Char enemy ) {
		if (pumpedUp == 1) {
			pumpedUp++;
			((GooSprite)sprite).pumpUp( pumpedUp );

			spend( attackDelay() );

			return true;
		} else if (pumpedUp >= 2 || Random.Int( (HP*2 <= HT) ? 2 : 5 ) > 0) {

			boolean visible = Dungeon.level.heroFOV[pos];

			if (visible) {
				if (pumpedUp >= 2) {
					((GooSprite) sprite).pumpAttack();
				} else {
					sprite.attack(enemy.pos);
				}
			} else {
				if (pumpedUp >= 2){
					((GooSprite)sprite).triggerEmitters();
				}
				attack( enemy );
				Invisibility.dispel(this);
				spend( attackDelay() );
			}

			return !visible;

		} else {

			if (Dungeon.isChallenged(Challenges.STRONGER_BOSSES)){
				pumpedUp += 2;
				//don't want to overly punish players with slow move or attack speed
				spend(GameMath.gate(attackDelay(), (int)Math.ceil(enemy.cooldown()), 3*attackDelay()));
			} else {
				pumpedUp++;
				spend( attackDelay() );
			}

			((GooSprite)sprite).pumpUp( pumpedUp );

			if (Dungeon.level.heroFOV[pos]) {
				sprite.showStatus( CharSprite.WARNING, Messages.get(this, "!!!") );
				GLog.n( Messages.get(this, "pumpup") );
			}

			return true;
		}
	}

	@Override
	public boolean attack( Char enemy, float dmgMulti, float dmgBonus, float accMulti ) {
		boolean result = super.attack( enemy, dmgMulti, dmgBonus, accMulti );
		if (pumpedUp > 0) {
			pumpedUp = 0;
			if (enemy == Dungeon.hero) {
				Statistics.qualifiedForBossChallengeBadge = false;
				Statistics.bossScores[0] -= 100;
			}
		}
		return result;
	}

	@Override
	protected boolean getCloser( int target ) {
		if (pumpedUp != 0) {
			pumpedUp = 0;
			sprite.idle();
		}
		return super.getCloser( target );
	}

	@Override
	protected boolean getFurther(int target) {
		if (pumpedUp != 0) {
			pumpedUp = 0;
			sprite.idle();
		}
		return super.getFurther( target );
	}

	@Override
	public void damage(int dmg, Object src) {
		if (com.shatteredpixel.shatteredpixeldungeon.levels.BossGate.shut( this )){   //보스방 밖에서는 통하지 않고 깨어나지도 않음
			super.damage( dmg, src );
			return;
		}
		if (!BossHealthBar.isAssigned()){
			BossHealthBar.assignBoss( this );
			Dungeon.level.seal();
		}
		boolean bleeding = (HP*2 <= HT);
		super.damage(dmg, src);
		if ((HP*2 <= HT) && !bleeding){
			BossHealthBar.bleed(true);
			sprite.showStatus(CharSprite.WARNING, Messages.get(this, "enraged"));
			((GooSprite)sprite).spray(true);
			yell(Messages.get(this, "gluuurp"));
		}
		LockedFloor lock = Dungeon.hero.buff(LockedFloor.class);
		if (lock != null && !isImmune(src.getClass()) && !isInvulnerable(src.getClass())){
			if (Dungeon.isChallenged(Challenges.STRONGER_BOSSES))   lock.addTime(dmg);
			else                                                    lock.addTime(dmg*1.5f);
		}
	}

	@Override
	public void die( Object cause ) {
		
		super.die( cause );
		
		Dungeon.level.unseal();
		
		GameScene.bossSlain();
		//모드: 뒤집힌 던전에서는 이미 열린 문으로 들어왔으므로 열쇠가 필요 없음
		if (!Dungeon.level.reversed) Dungeon.level.drop( new WornKey( Dungeon.depth ), pos ).sprite.drop();
		
		//60% chance of 2 blobs, 30% chance of 3, 10% chance for 4. Average of 2.5
		int blobs = Random.chances(new float[]{0, 0, 6, 3, 1});
		for (int i = 0; i < blobs; i++){
			int ofs;
			do {
				ofs = PathFinder.NEIGHBOURS8[Random.Int(8)];
			} while (!Dungeon.level.passable[pos + ofs]);
			Dungeon.level.drop( new GooBlob(), pos + ofs ).sprite.drop( pos );
		}
		
		com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossReward( this );
		Badges.validateBossSlain();
		if (Statistics.qualifiedForBossChallengeBadge){
			Badges.validateBossChallengeCompleted();
		}
		Statistics.bossScores[0] += 1000;
		
		yell( Messages.get(this, "defeated") );
	}
	
	@Override
	public void notice() {
		super.notice();
		if (!BossHealthBar.isAssigned()) {
			BossHealthBar.assignBoss(this);
			Dungeon.level.seal();
			yell(Messages.get(this, "notice"));
			for (Char ch : Actor.chars()){
				if (ch instanceof DriedRose.GhostHero){
					((DriedRose.GhostHero) ch).sayBoss();
				}
			}
		}
	}

	private final String PUMPEDUP = "pumpedup";
	private final String HEALINC = "healinc";

	@Override
	public void storeInBundle( Bundle bundle ) {

		super.storeInBundle( bundle );

		bundle.put( PUMPEDUP , pumpedUp );
		bundle.put( HEALINC, healInc );
		bundle.put( "skill_cd", skillCD );
		bundle.put( "splits", splits );
		bundle.put( "last_wave", lastWave );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {

		super.restoreFromBundle( bundle );

		pumpedUp = bundle.getInt( PUMPEDUP );
		if (state != SLEEPING) BossHealthBar.assignBoss(this);
		if ((HP*2 <= HT)) BossHealthBar.bleed(true);

		healInc = bundle.getInt(HEALINC);
		skillCD = bundle.getInt( "skill_cd" );
		splits = bundle.getInt( "splits" );
		lastWave = bundle.getBoolean( "last_wave" );
	}
	
}
