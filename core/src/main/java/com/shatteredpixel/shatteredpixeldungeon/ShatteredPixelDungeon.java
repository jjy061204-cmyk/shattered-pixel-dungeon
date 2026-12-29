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

package com.shatteredpixel.shatteredpixeldungeon;

import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.TitleScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.WelcomeScene;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.DeviceCompat;
import com.watabou.utils.PlatformSupport;

public class ShatteredPixelDungeon extends Game {

	//rankings from v1.2.3 and older use a different score formula, so this reference is kept
	public static final int v1_2_3 = 628;

	//savegames from versions older than v3.1.1 are no longer supported, and data from them is ignored
	public static final int v3_1_1 = 850;
	public static final int v3_2_1 = 861; //last version for Android 4.4- and Java 8
	public static final int v3_2_5 = 877;
	public static final int v3_3_0 = 883;

	//starting here we are doing 2 version codes per public update, so use code-1 to get both
	public static final int v4_0_0 = 911;
	
	public ShatteredPixelDungeon( PlatformSupport platform ) {
		super( sceneClass == null ? WelcomeScene.class : sceneClass, platform );

		//pre-v3.3.0
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.keys.WornKey.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.keys.SkeletonKey" );

		//모드: 삭제한 우사기 토벌봉은 예전 저장에서 소검으로 불러옴
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Shortsword.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.UsagiRod" );

		//모드: 뱀파이어 갑옷 능력 '불멸의 피'는 진조의 왕관에 합쳐지고 그 자리는 '혈검 개방'이 됨 (예전 저장은 혈검 개방으로)
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline.class,
				"com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.UndyingBlood" );
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline.Blade.class,
				"com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.UndyingBlood$Tracker" );

		//모드: 본스터는 에너지 음료로 바뀜 (예전 저장의 음료와 걸려 있던 버프)
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.food.Bonster" );
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.EnergyRush.class,
				"com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BonsterRush" );

		//모드: 통솔의 반지는 몰입의 반지로 바뀜 (12-29)
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfFocus.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfCommand" );
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfFocus.Focus.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfCommand$Command" );

		//모드: 방어의 마법부여는 없어지고 그 자리를 감속의 마법부여가 이어받음 (12-29)
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Slowing.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blocking" );
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blocking$BlockBuff" );

		//모드: 염통꼬치는 토마토 베이컨 꼬치로 바뀜
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods.BaconTomatoSkewer.class,
				"com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods$HeartSkewer" );

		//모드: 도박사 갑옷 기술 '운명의 룰렛'은 '운명의 동전'으로 바뀜 (예전 저장의 기술과 걸려 있던 버프)
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.FateCoin.class,
				"com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.FateRoulette" );
		com.watabou.utils.Bundle.addAlias(
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CoinFlip.class,
				"com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins" );
		for (Class<?> c : com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CoinFlip.BOONS){
			com.watabou.utils.Bundle.addAlias( c,
					"com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins$" + c.getSimpleName() );
		}

	}
	
	@Override
	public void create() {
		super.create();

		//모드: 튕기면 원인을 남겨 다음 실행 때 보여 줌
		com.shatteredpixel.shatteredpixeldungeon.utils.CrashLog.install();

		updateSystemUI();
		SPDAction.loadBindings();
		
		Music.INSTANCE.enable( SPDSettings.music() );
		Music.INSTANCE.volume( SPDSettings.musicVol()*SPDSettings.musicVol()/100f );
		Sample.INSTANCE.enable( SPDSettings.soundFx() );
		Sample.INSTANCE.volume( SPDSettings.SFXVol()*SPDSettings.SFXVol()/100f );

		Sample.INSTANCE.load( Assets.Sounds.all );
		
	}

	@Override
	public void finish() {
		if (!DeviceCompat.isiOS()) {
			super.finish();
		} else {
			//can't exit on iOS (Apple guidelines), so just go to title screen
			switchScene(TitleScene.class);
		}
	}

	public static void switchNoFade(Class<? extends PixelScene> c){
		switchNoFade(c, null);
	}

	public static void switchNoFade(Class<? extends PixelScene> c, SceneChangeCallback callback) {
		PixelScene.noFade = true;
		switchScene( c, callback );
	}
	
	public static void seamlessResetScene(SceneChangeCallback callback) {
		if (scene() instanceof PixelScene){
			((PixelScene) scene()).saveWindows();
			switchNoFade((Class<? extends PixelScene>) sceneClass, callback );
		} else {
			resetScene();
		}
	}
	
	public static void seamlessResetScene(){
		seamlessResetScene(null);
	}
	
	@Override
	protected void switchScene() {
		super.switchScene();
		if (scene instanceof PixelScene){
			((PixelScene) scene).restoreWindows();
		}
	}
	
	@Override
	public void resize( int width, int height ) {
		if (width == 0 || height == 0){
			return;
		}

		if (scene instanceof PixelScene &&
				(height != Game.height || width != Game.width)) {
			PixelScene.noFade = true;
			((PixelScene) scene).saveWindows();
		}

		super.resize( width, height );

		updateDisplaySize();

	}
	
	@Override
	public void destroy(){
		super.destroy();
		GameScene.endActorThread();
	}
	
	public void updateDisplaySize(){
		platform.updateDisplaySize();
	}

	public static void updateSystemUI() {
		platform.updateSystemUI();
	}
}